// A71Island: SpringBoard geometry for the system Dynamic Island on the Galaxy A71 (iOS 26.6.2, 23G90).
//
// The island code is in every iOS 26 SpringBoard; it turns on for MobileGestalt ArtworkDeviceSubType 2556
// (iPhone 14 Pro). That subtype alone gave the A71 a red status bar: UIKit then expects an exclusion area that the
// iPhone 11 screen type (414x896 pt) does not have. SpringBoard computes the geometry once and hands it to every app
// (UISDisplayContext), so these hooks run in SpringBoard only:
//   +[UISDisplaySingleRectShape sb_displayShapeForScreenType:]  exclusion area (points) -> DynamicSplit status bar
//   -[SBUISystemApertureLayoutMetrics sensorRegionSize]          size of the pill; compact/minimal sizes derive from it
//   -[SBUISystemApertureLayoutMetrics minimumScreenEdgeInsets]   top gap of the pill
//   -[SBUISystemApertureLayoutMetrics interSensorRegionInWindowSpace]  privacy dot position
//   +[SBHDefaultIconListLayoutProvider currentDeviceScreenType]  optional (HomeScreenType > 0): home grid type
// Approach after Viva's SpringBoard display hooks (Redmi Note 11 Pro 4G, github.com/nik300/viva-gpu); own code.
//
// Loaded by an extra LC_LOAD_DYLIB in SpringBoard (re-signed ad hoc, identifier and entitlements kept).
// Preferences: /var/mobile/Library/Preferences/org.a71.island.plist, every number optional; Enabled = NO disables.
// Log: os_log subsystem org.a71.island (reaches the USB console with sweetdtlog=SpringBoard).
#import <UIKit/UIKit.h>
#import <objc/runtime.h>
#import <objc/message.h>
#import <os/log.h>
#import <sys/sysctl.h>
#import <signal.h>

static os_log_t ILog;
// os_log does not reach the USB console without sweetdtlog=SpringBoard: every line also goes to
// /var/mobile/Library/Caches/a71island.log (readable from TWRP), restarted at each SpringBoard launch.
static void IFile(NSString *line) {
    static FILE *f;
    if (!f) f = fopen("/var/mobile/Library/Caches/a71island.log", "w");
    if (!f) return;
    fprintf(f, "%s\n", line.UTF8String);
    fflush(f);
}
#define ILOG(fmt, ...) do { NSString *s_ = [NSString stringWithFormat:@fmt, ##__VA_ARGS__]; \
    os_log(ILog, "A71ISLAND %{public}@", s_); IFile(s_); } while (0)

// Points on the 414x896 pt screen. Apple's 2556 pill is 125 x 36.67 pt at 11.33 pt from the top; the A71 punch hole
// sits at the top centre, inside that box.
static double IScreenW = 414.0;
static double IIslandW = 125.0, IIslandH = 36.667, IIslandTop = 11.333;
static double IAvoidW = 150.0;     // status bar keeps this width free around the pill
static double IShapeTop = -1, IShapeH = 0;   // status bar exclusion rect (ShapeTop/ShapeHeight), default = the pill
static double IInterW = 9.0;       // privacy dot slot
static long IHomeType = 0;         // 0 = SpringBoard's own

// -[SBFolderView updateVisibleColumnRange] (SpringBoardHome 0x1c17fbe74) asks iconVisibilityHandling what to do while a
// page scrolls: 1 (Apple's) builds and removes icon views column by column, 0 a page at a time, 2 keeps every page's
// icons. Building them took about half of SpringBoard's main thread during a swipe on the A71.
static long IIconHandling = 2;     // preference IconVisibility; -1 = SpringBoard's own

static IMP IOrigInsets, IOrigHomeType, IOrigHandling;

static double INum(NSDictionary *d, NSString *k, double def) {
    id v = d[k];
    return [v respondsToSelector:@selector(doubleValue)] ? [v doubleValue] : def;
}

static BOOL IHook(NSString *cls, SEL sel, BOOL meta, id block, IMP *orig) {
    Class c = NSClassFromString(cls);
    if (c && meta) c = object_getClass(c);
    Method m = c ? class_getInstanceMethod(c, sel) : NULL;
    if (!m) {
        ILOG("hook missing: %@ %s", cls, sel_getName(sel));
        return NO;
    }
    IMP old = method_setImplementation(m, imp_implementationWithBlock(block));
    if (orig) *orig = old;
    ILOG("hooked %@ %s", cls, sel_getName(sel));
    return YES;
}

static void IInstall(void) {
    IHook(@"SBUISystemApertureLayoutMetrics", @selector(sensorRegionSize), NO, ^CGSize(id self) {
        return CGSizeMake(IIslandW, IIslandH);
    }, NULL);
    IHook(@"SBUISystemApertureLayoutMetrics", @selector(minimumScreenEdgeInsets), NO, ^NSDirectionalEdgeInsets(id self) {
        NSDirectionalEdgeInsets i = ((NSDirectionalEdgeInsets (*)(id, SEL))IOrigInsets)(self, @selector(minimumScreenEdgeInsets));
        i.top = IIslandTop;
        return i;
    }, &IOrigInsets);
    IHook(@"SBUISystemApertureLayoutMetrics", @selector(interSensorRegionInWindowSpace), NO, ^CGRect(id self) {
        return CGRectMake(IScreenW / 2 - IInterW / 2, IIslandTop, IInterW, IIslandH);
    }, NULL);
    IHook(@"UISDisplaySingleRectShape", NSSelectorFromString(@"sb_displayShapeForScreenType:"), YES, ^id(id self, NSInteger type) {
        double w = MAX(IAvoidW, IIslandW);
        CGRect r = CGRectMake(IScreenW / 2 - w / 2, IShapeTop >= 0 ? IShapeTop : IIslandTop, w, IShapeH > 0 ? IShapeH : IIslandH);
        ILOG("display shape for screen type %ld -> %@", (long)type, NSStringFromCGRect(r));
        id (*init)(id, SEL, CGRect) = (id (*)(id, SEL, CGRect))objc_msgSend;
        return init([NSClassFromString(@"UISDisplaySingleRectShape") alloc], @selector(initWithRect:), r);
    }, NULL);
    IHook(@"SBHDefaultIconListLayoutProvider", NSSelectorFromString(@"currentDeviceScreenType"), YES, ^unsigned long(id self) {
        unsigned long own = ((unsigned long (*)(id, SEL))IOrigHomeType)(self, NSSelectorFromString(@"currentDeviceScreenType"));
        static dispatch_once_t once;
        dispatch_once(&once, ^{ ILOG("home screen type %lu (override %ld)", own, IHomeType); });
        return IHomeType > 0 ? (unsigned long)IHomeType : own;
    }, &IOrigHomeType);
    if (IIconHandling >= 0 && IIconHandling <= 2) {
        Class root = NSClassFromString(@"SBRootFolderView");
        IHook(@"SBFolderView", NSSelectorFromString(@"iconVisibilityHandling"), NO, ^long long(id self) {
            if (root && [self isKindOfClass:root]) return IIconHandling;
            return ((long long (*)(id, SEL))IOrigHandling)(self, NSSelectorFromString(@"iconVisibilityHandling"));
        }, &IOrigHandling);
        ILOG("icon visibility handling %ld", IIconHandling);
    }
}

// Permanent pill (preference AlwaysPill, default YES): an iPhone's idle island is the black sensor housing and
// SpringBoard draws nothing there. Here a black pill in a pass-through window one level below SpringBoard's
// SystemAperture window, in its scene: the live island grows out of the same frame and covers it.
@interface A71PillWindow : UIWindow
@end
@implementation A71PillWindow
- (UIView *)hitTest:(CGPoint)p withEvent:(UIEvent *)e { return nil; }
- (BOOL)canBecomeKeyWindow { return NO; }
@end

static A71PillWindow *IPill, *ICorners;
static BOOL IAlwaysPill = YES;
static double ICornerR = 41.5;     // iPhone 11 display corner radius in points; preference CornerRadius, 0 = off

static NSArray *IAllWindows(void) {
    SEL s = NSSelectorFromString(@"allWindowsIncludingInternalWindows:onlyVisibleWindows:");
    if ([UIWindow respondsToSelector:s])
        return ((id (*)(id, SEL, BOOL, BOOL))objc_msgSend)(UIWindow.class, s, YES, NO);
    return UIApplication.sharedApplication.windows;
}

static void IShowPill(int attempt) {
    UIWindow *aperture = nil;
    for (UIWindow *w in IAllWindows()) {
        if ([NSStringFromClass(w.class) rangeOfString:@"SystemAperture"].location != NSNotFound) {
            aperture = w;
            break;
        }
    }
    if (!aperture || !aperture.windowScene) {
        if (attempt < 30) {
            dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 2 * NSEC_PER_SEC), dispatch_get_main_queue(), ^{ IShowPill(attempt + 1); });
        } else {
            ILOG("pill: no SystemAperture window after %d tries", attempt);
        }
        return;
    }
    CGRect sb = aperture.windowScene.coordinateSpace.bounds;
    if (ICornerR > 0 && !ICorners) {
        // iPhone screen corners: everything outside a rounded rectangle of the screen is drawn black, above
        // every SpringBoard window (apps included), so the A71's squarer panel corners read as an iPhone's.
        ICorners = [[A71PillWindow alloc] initWithWindowScene:aperture.windowScene];
        ICorners.userInteractionEnabled = NO;
        ICorners.backgroundColor = UIColor.clearColor;
        ICorners.frame = sb;
        CAShapeLayer *mask = [CAShapeLayer layer];
        UIBezierPath *path = [UIBezierPath bezierPathWithRect:sb];
        [path appendPath:[UIBezierPath bezierPathWithRoundedRect:sb cornerRadius:ICornerR]];
        mask.path = path.CGPath;
        mask.fillRule = kCAFillRuleEvenOdd;
        mask.fillColor = UIColor.blackColor.CGColor;
        [ICorners.layer addSublayer:mask];
        ICorners.windowLevel = aperture.windowLevel + 100;
        ICorners.hidden = NO;
        ILOG("corners: radius %.2f on %@ at level %.0f", ICornerR, NSStringFromCGRect(sb), ICorners.windowLevel);
    }
    if (!IAlwaysPill) return;
    if (!IPill) {
        IPill = [[A71PillWindow alloc] initWithWindowScene:aperture.windowScene];
        IPill.userInteractionEnabled = NO;
        IPill.backgroundColor = UIColor.clearColor;
        UIView *pill = [UIView new];
        pill.backgroundColor = UIColor.blackColor;
        pill.layer.cornerRadius = IIslandH / 2;
        pill.layer.cornerCurve = kCACornerCurveContinuous;
        [IPill addSubview:pill];
        pill.tag = 71;
    }
    CGRect b = aperture.windowScene.coordinateSpace.bounds;
    IPill.frame = b;
    [IPill viewWithTag:71].frame = CGRectMake(b.origin.x + b.size.width / 2 - IIslandW / 2, IIslandTop, IIslandW, IIslandH);
    IPill.windowLevel = aperture.windowLevel - 1;
    IPill.hidden = NO;
    ILOG("pill: %@ at level %.0f under %@", NSStringFromCGRect([IPill viewWithTag:71].frame),
         IPill.windowLevel, NSStringFromClass(aperture.class));
}

// A PosterBoard that outlived the previous SpringBoard (respring, or backboardd crash) never gives the new one its
// wallpaper again (Bergamota NOTES, boot 46, same on iOS 26 here 2026-11-22): SIGTERM a PosterBoard whose start time
// is before ours; SpringBoard launches a fresh one. Preference RestartStalePosterBoard (default YES).
static void IRestartStalePosterBoard(void) {
    struct kinfo_proc self_info;
    size_t len = sizeof(self_info);
    int mib_self[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PID, getpid() };
    if (sysctl(mib_self, 4, &self_info, &len, NULL, 0) != 0) return;
    struct timeval me = self_info.kp_proc.p_starttime;
    int mib[3] = { CTL_KERN, KERN_PROC, KERN_PROC_ALL };
    size_t size = 0;
    if (sysctl(mib, 3, NULL, &size, NULL, 0) != 0 || !size) return;
    size += size / 4;
    struct kinfo_proc *list = malloc(size);
    if (!list) return;
    if (sysctl(mib, 3, list, &size, NULL, 0) == 0) {
        for (size_t i = 0; i < size / sizeof(*list); i++) {
            struct extern_proc *p = &list[i].kp_proc;
            if (strncmp(p->p_comm, "PosterBoard", sizeof(p->p_comm)) != 0) continue;
            struct timeval t = p->p_starttime;
            BOOL older = t.tv_sec < me.tv_sec || (t.tv_sec == me.tv_sec && t.tv_usec < me.tv_usec);
            ILOG("PosterBoard %d started %ld, SpringBoard %d started %ld: %s", p->p_pid, (long)t.tv_sec, getpid(),
                 (long)me.tv_sec, older ? "stale, SIGTERM" : "fresh");
            if (older) kill(p->p_pid, SIGTERM);
        }
    }
    free(list);
}

// Wallpaper. While the live poster sleeps SpringBoard shows a saved picture of it (RuntimeSnapshot-home/lock.atx). At boot
// it takes that picture as soon as the poster's scene has layers, but Mercury draws its first frame later on the A71: the
// picture was saved empty and stayed on the screen as a black wallpaper. Every new picture is checked here; for an empty
// one SpringBoard's own "needs a new snapshot" is raised again until the poster has drawn. Preference CheckWallpaper.
static IMP IOrigPostprocess;

static int ISnapshotMax(UIImage *image) {     // brightest colour value of the picture, -1 = cannot tell
    if (![image isKindOfClass:UIImage.class] || image.size.width < 1) return -1;
    enum { N = 24 };
    uint8_t px[N * N * 4] = {0};
    CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
    CGContextRef c = CGBitmapContextCreate(px, N, N, 8, N * 4, cs, (CGBitmapInfo)kCGImageAlphaPremultipliedLast);
    CGColorSpaceRelease(cs);
    if (!c) return -1;
    UIGraphicsPushContext(c);
    [image drawInRect:CGRectMake(0, 0, N, N)];
    UIGraphicsPopContext();
    CGContextRelease(c);
    int most = 0;
    for (int i = 0; i < N * N * 4; i++)
        if ((i & 3) != 3 && px[i] > most) most = px[i];
    return most;
}

static void ICheckSnapshot(id vc, UIImage *image) {
    static char key;
    const int most = ISnapshotMax(image);
    const long variant = ((long (*)(id, SEL))objc_msgSend)(vc, NSSelectorFromString(@"variant"));
    __weak id weak = vc;
    dispatch_async(dispatch_get_main_queue(), ^{
        id self = weak;
        if (!self) return;
        int tries = [objc_getAssociatedObject(self, &key) intValue];
        ILOG("wallpaper picture: variant %ld brightest %d after %d empty", variant, most, tries);
        if (most != 0) {
            objc_setAssociatedObject(self, &key, nil, OBJC_ASSOCIATION_RETAIN);
            return;
        }
        if (tries >= 30) return;              // a wallpaper that really is black
        objc_setAssociatedObject(self, &key, @(tries + 1), OBJC_ASSOCIATION_RETAIN);
        const int64_t wait = tries < 5 ? 2 : 10;
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, wait * NSEC_PER_SEC), dispatch_get_main_queue(), ^{
            id again = weak;
            if (again) ((void (*)(id, SEL, id))objc_msgSend)(again, NSSelectorFromString(@"setNeedsNewSnapshot:"), @"A71: the last one was empty");
        });
    });
}

static void IInstallWallpaperCheck(void) {
    SEL sel = NSSelectorFromString(@"postprocessNewSnapshot:orSnapshotBundle:colorStatistics:metadata:completion:");
    IHook(@"PBUIPosterVariantViewController", sel, NO, ^(id self, id image, id bundle, id stats, id metadata, id done) {
        @try {
            ICheckSnapshot(self, image);
        } @catch (NSException *e) {
            ILOG("wallpaper check: %@", e);
        }
        ((void (*)(id, SEL, id, id, id, id, id))IOrigPostprocess)(self, sel, image, bundle, stats, metadata, done);
    }, &IOrigPostprocess);
}

__attribute__((constructor)) static void IInit(void) {
    @autoreleasepool {
        ILog = os_log_create("org.a71.island", "tweak");
        if (strcmp(getprogname(), "SpringBoard") != 0) return;
        NSDictionary *p = [NSDictionary dictionaryWithContentsOfFile:@"/var/mobile/Library/Preferences/org.a71.island.plist"];
        if (p[@"Enabled"] && ![p[@"Enabled"] boolValue]) {
            ILOG("disabled by preference");
            return;
        }
        IScreenW = INum(p, @"ScreenWidth", IScreenW);
        IIslandW = INum(p, @"IslandWidth", IIslandW);
        IIslandH = INum(p, @"IslandHeight", IIslandH);
        IIslandTop = INum(p, @"IslandTop", IIslandTop);
        IAvoidW = INum(p, @"StatusBarAvoidWidth", IAvoidW);
        IShapeTop = INum(p, @"ShapeTop", IShapeTop);
        IShapeH = INum(p, @"ShapeHeight", IShapeH);
        IHomeType = (long)INum(p, @"HomeScreenType", IHomeType);
        IIconHandling = (long)INum(p, @"IconVisibility", IIconHandling);
        if (!p[@"RestartStalePosterBoard"] || [p[@"RestartStalePosterBoard"] boolValue]) IRestartStalePosterBoard();
        if (p[@"AlwaysPill"]) IAlwaysPill = [p[@"AlwaysPill"] boolValue];
        ICornerR = INum(p, @"CornerRadius", ICornerR);
        if (IAlwaysPill || ICornerR > 0) {
            [[NSNotificationCenter defaultCenter] addObserverForName:UIApplicationDidFinishLaunchingNotification object:nil
                                                               queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification *n) {
                dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 3 * NSEC_PER_SEC), dispatch_get_main_queue(), ^{ IShowPill(0); });
            }];
        }
        @try {
            IInstall();
            if (!p[@"CheckWallpaper"] || [p[@"CheckWallpaper"] boolValue]) IInstallWallpaperCheck();
        } @catch (NSException *e) {
            ILOG("install: %@", e);
        }
        ILOG("active: pill %.2fx%.2f at %.2f pt on %.0f pt", IIslandW, IIslandH, IIslandTop, IScreenW);
    }
}
