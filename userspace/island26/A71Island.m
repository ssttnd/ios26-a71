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

// Points. Apple's 2556 pill is 125 x 36.67 pt at 11.33 pt from the top; the A71 punch hole
// sits at the top centre, inside that box.
static double IScreenW = 375.0;   // the scene in points (A71: 375x812); 414 put the kept-free area 20 pt too far right: no room for bars
static double IIslandW = 125.0, IIslandH = 36.667, IIslandTop = 11.333;
static double IAvoidW = 137.0;     // status bar keeps this width free around the pill: 6 pt a side, as on the iPhone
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

// ---- Smoothness -------------------------------------------------------------------------------------------------
// What SpringBoard does for nothing during swipes, found and measured on the Xiaomi Mi 9T (the same SM7150) by the
// davinci port of HakiOS (userland/src/inject_sb.c, docs/PORTING-NOTES.md; APSL 2.0); our own code after it.
// Preference Smooth is a mask, default all:
//   1  display links that prefer less than 60 a second although they may run at 60 or more go at the panel's rate
//      (AnimationKit's spring link asks 20..120 preferring 30: a page then settles at 30 frames a second);
//   2  pages out of view, their icons and widgets stay "visible" while the home screen is, so a swipe does not take
//      every widget's controller down and make it again; the App Library stays prewarmed once it was;
//   4  the App Library's pods are not updated while the library is off screen, and catch up as it comes into view;
//   8  widget host updates that change nothing are left out;
//   16 the home screen is not hidden and shown again around Control Center;
//   32 (off) widgets on pages out of view are not paused either. It was part of 2. The port measured it again on
//      2026-12-26: with those widgets left paused, frames of 33 ms and more in the home swipes went from 36-45 to 1-3;
//   64 Control Center's status bar is kept from one presentation to the next instead of being built each time.
static long ISmooth = 95;

static BOOL ISameTypes(const char *a, const char *b) {      // alike but for the offsets the compiler chooses
    if (!a || !b) return NO;
    for (;; a++, b++) {
        while (*a >= '0' && *a <= '9') a++;
        while (*b >= '0' && *b <= '9') b++;
        if (*a != *b) return NO;
        if (!*a) return YES;
    }
}

static Method IFind(NSString *cls, NSString *sel, BOOL meta, const char *types) {
    Class c = NSClassFromString(cls);
    if (c && meta) c = object_getClass(c);
    Method m = c ? class_getInstanceMethod(c, NSSelectorFromString(sel)) : NULL;
    if (m && ISameTypes(method_getTypeEncoding(m), types)) return m;
    ILOG("smooth: %@ %@: %s", cls, sel, m ? method_getTypeEncoding(m) : "not found");
    return NULL;
}

typedef struct { float minimum, maximum, preferred; } IRateRange;
static char IFullRateKey;

static void ISmoothLinks(void) {
    Method made = IFind(@"CADisplayLink", @"displayLinkWithTarget:selector:", YES, "@32@0:8@16:24");
    Method fps = IFind(@"CADisplayLink", @"setPreferredFramesPerSecond:", NO, "v24@0:8q16");
    Method range = IFind(@"CADisplayLink", @"setPreferredFrameRateRange:", NO, "v28@0:8{CAFrameRateRange=fff}16");
    if (!made || !fps || !range) return;
    static id (*oMade)(id, SEL, id, SEL);
    static void (*oFps)(id, SEL, long);
    static void (*oRange)(id, SEL, IRateRange);
    oMade = (void *)method_getImplementation(made);
    oFps = (void *)method_getImplementation(fps);
    oRange = (void *)method_getImplementation(range);
    SEL sMade = method_getName(made), sFps = method_getName(fps), sRange = method_getName(range);
    method_setImplementation(made, imp_implementationWithBlock(^id(id self, id target, SEL action) {
        id link = oMade(self, sMade, target, action);
        if (link && target && strcmp(object_getClassName(target), "UIViewInProcessAnimationManager") == 0)
            objc_setAssociatedObject(link, &IFullRateKey, @YES, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        return link;
    }));
    method_setImplementation(fps, imp_implementationWithBlock(^(id self, long n) {
        oFps(self, sFps, objc_getAssociatedObject(self, &IFullRateKey) ? 0 : n);
    }));
    method_setImplementation(range, imp_implementationWithBlock(^(id self, IRateRange r) {
        BOOL slow = r.preferred > 0 && r.preferred < 60 && (r.maximum == 0 || r.maximum >= 60);
        if (slow || objc_getAssociatedObject(self, &IFullRateKey)) r = (IRateRange){ 0, 0, 0 };
        oRange(self, sRange, r);
    }));
    ILOG("smooth: display links at the panel's rate");
}

// SBHContentVisibility: 0 visible, 1 obscured, 2 hidden, 3 visible while transitioning
static long IFolderVisibility = -1;
static BOOL ILibraryWarm;

static void ISmoothPages(void) {
    Method update = IFind(@"SBFolderView", @"updateVisibleCellsPrefetchingNextIconIfPossible:defaultContentVisibility:prefetchingContext:", YES, "v36@0:8B16q20@28");
    if (!update) update = IFind(@"SBFolderView", @"updateVisibleCellsPrefetchingNextIconIfPossible:defaultContentVisibility:prefetchingContext:", YES, "v36@0:8B16Q20@28");
    Method list = IFind(@"SBIconListView", @"setContentVisibility:", NO, "v24@0:8Q16");
    if (!list) list = IFind(@"SBIconListView", @"setContentVisibility:", NO, "v24@0:8q16");
    Method icon = IFind(@"SBIconView", @"setContentVisibility:", NO, "v24@0:8Q16");
    if (!icon) icon = IFind(@"SBIconView", @"setContentVisibility:", NO, "v24@0:8q16");
    Class iconClass = NSClassFromString(@"SBIconView");
    if (!list || !icon || !update) return;
    static void (*oUpdate)(id, SEL, BOOL, long, id);
    static void (*oList)(id, SEL, long);
    static void (*oIcon)(id, SEL, long);
    oUpdate = (void *)method_getImplementation(update);
    oList = (void *)method_getImplementation(list);
    oIcon = (void *)method_getImplementation(icon);
    SEL sUpdate = method_getName(update), sVis = method_getName(list);
    method_setImplementation(update, imp_implementationWithBlock(^(id self, BOOL prefetch, long visibility, id context) {
        long saved = IFolderVisibility;
        IFolderVisibility = visibility;
        oUpdate(self, sUpdate, prefetch, visibility, context);
        IFolderVisibility = saved;
    }));
    method_setImplementation(list, imp_implementationWithBlock(^(id self, long v) {
        oList(self, sVis, IFolderVisibility == 0 && (v == 1 || v == 2) ? 0 : v);
    }));
    method_setImplementation(icon, imp_implementationWithBlock(^(id self, long v) {
        if ((IFolderVisibility == 0 && (v == 1 || v == 2)) || (v == 3 && object_getClass(self) == iconClass)) v = 0;
        oIcon(self, sVis, v);
    }));
    SEL sGet = NSSelectorFromString(@"contentVisibility");
    Method upd = IFind(@"SBIconListView", @"updateIconViewVisibility", NO, "v16@0:8");
    if (upd && [NSClassFromString(@"SBIconListView") instancesRespondToSelector:sGet]) {
        static void (*oUpd)(id, SEL);
        oUpd = (void *)method_getImplementation(upd);
        SEL sUpd = method_getName(upd);
        method_setImplementation(upd, imp_implementationWithBlock(^(id self) {
            long saved = IFolderVisibility;
            IFolderVisibility = ((long (*)(id, SEL))objc_msgSend)(self, sGet);
            oUpd(self, sUpd);
            IFolderVisibility = saved;
        }));
    }
    // a widget's icon on a page out of view is paused, which counts as obscured and takes its controller down
    Method eff = class_getInstanceMethod(iconClass, NSSelectorFromString(@"effectiveContentVisibility"));
    SEL sCtl = NSSelectorFromString(@"customIconImageViewController");
    if ((ISmooth & 32) && eff && [iconClass instancesRespondToSelector:sCtl] && [iconClass instancesRespondToSelector:sGet]) {
        static long (*oEff)(id, SEL);
        oEff = (void *)method_getImplementation(eff);
        SEL sEff = method_getName(eff);
        method_setImplementation(eff, imp_implementationWithBlock(^long(id self) {
            long v = oEff(self, sEff);
            if (v == 1 && object_getClass(self) == iconClass && ((id (*)(id, SEL))objc_msgSend)(self, sCtl) != nil &&
                ((long (*)(id, SEL))objc_msgSend)(self, sGet) == 0) v = 0;
            return v;
        }));
    }
    Method warm = IFind(@"SBHLibraryViewController", @"setShouldPrewarmContent:", NO, "v20@0:8B16");
    if (warm) {
        static void (*oWarm)(id, SEL, BOOL);
        oWarm = (void *)method_getImplementation(warm);
        SEL sWarm = method_getName(warm);
        method_setImplementation(warm, imp_implementationWithBlock(^(id self, BOOL on) {
            if (!on && ILibraryWarm) return;
            ILibraryWarm = ILibraryWarm || on;
            oWarm(self, sWarm, on);
        }));
    }
    ILOG("smooth: pages keep their visibility, widgets out of view %s", ISmooth & 32 ? "go on" : "are paused");
}

@interface A71PodCall : NSObject
@property long cells;
@property unsigned order;
@property (strong) id visible, prefetched;
@end
@implementation A71PodCall
@end

static NSMapTable *IPodCalls;       // pod list (weak) -> its last update left out
static unsigned IPodOrder, IPodDeferred;
static char IPodSeenKey;
static void (*IPodOriginal)(id, SEL, long, id, id);
static SEL IPodSel;

static BOOL IOnScreen(UIView *v) {      // NO only when it is in a window and wholly to the left or right of it
    UIWindow *w = v.window;
    if (!w || v.bounds.size.width <= 0) return YES;
    CGRect r = [v convertRect:v.bounds toView:nil], s = w.bounds;
    return CGRectGetMinX(r) < CGRectGetMaxX(s) && CGRectGetMaxX(r) > CGRectGetMinX(s);
}

static void IPodReplay(void) {
    if (!IPodCalls.count) return;
    NSMutableArray *lists = [NSMutableArray new];
    for (UIView *l in IPodCalls.keyEnumerator) if (IOnScreen(l)) [lists addObject:l];
    [lists sortUsingComparator:^NSComparisonResult(id a, id b) {
        unsigned x = [[IPodCalls objectForKey:a] order], y = [[IPodCalls objectForKey:b] order];
        return x < y ? NSOrderedAscending : x > y ? NSOrderedDescending : NSOrderedSame;
    }];
    for (UIView *l in lists) {
        A71PodCall *c = [IPodCalls objectForKey:l];
        [IPodCalls removeObjectForKey:l];
        if (c) IPodOriginal(l, IPodSel, c.cells, c.visible, c.prefetched);
    }
}

static BOOL IAfter(NSString *cls, NSString *sel, const char *types, int kind) {     // IPodReplay after the original
    Method m = IFind(cls, sel, NO, types);
    if (!m) return NO;
    IMP old = method_getImplementation(m);
    SEL s = method_getName(m);
    id block = kind == 0 ? (id)^(id self, long v) { ((void (*)(id, SEL, long))old)(self, s, v); IPodReplay(); }
             : kind == 1 ? (id)^(id self, BOOL v) { ((void (*)(id, SEL, BOOL))old)(self, s, v); IPodReplay(); }
             : (id)^(id self, id v) { ((void (*)(id, SEL, id))old)(self, s, v); IPodReplay(); };
    method_setImplementation(m, imp_implementationWithBlock(block));
    return YES;
}

static void ISmoothLibrary(void) {
    NSString *set = @"setCellVisibility:visibleGridCellIndexes:prefetchedGridCellIndexes:";
    Method cells = IFind(@"SBHLibraryCategoryPodIconListView", set, NO, "v40@0:8q16@24@32");
    if (!cells) cells = IFind(@"SBHLibraryCategoryPodIconListView", set, NO, "v40@0:8Q16@24@32");
    if (!cells) return;
    // without the page change nothing would ever run what was left out
    if (!IAfter(@"SBRootFolderView", @"_currentPageIndexDidChangeFromPageIndex:", "v24@0:8q16", 0)) return;
    IAfter(@"SBFolderView", @"scrollViewDidScroll:", "v24@0:8@16", 2);
    IAfter(@"SBHLibraryViewController", @"setContentVisibility:", "v24@0:8Q16", 0);
    IAfter(@"SBHLibraryViewController", @"setShouldPrewarmContent:", "v20@0:8B16", 1);
    IPodCalls = [NSMapTable weakToStrongObjectsMapTable];
    IPodSel = NSSelectorFromString(set);
    IPodOriginal = (void *)method_getImplementation(cells);
    IMP imp = imp_implementationWithBlock(^(UIView *self, long c, id visible, id prefetched) {
        if (objc_getAssociatedObject(self, &IPodSeenKey) && !IOnScreen(self)) {
            A71PodCall *call = [A71PodCall new];
            call.cells = c;
            call.visible = visible;
            call.prefetched = prefetched;
            call.order = ++IPodOrder;
            [IPodCalls setObject:call forKey:self];
            if (++IPodDeferred % 200 == 1) ILOG("smooth: %u library pod updates left out", IPodDeferred);
            return;
        }
        [IPodCalls removeObjectForKey:self];
        IPodOriginal(self, IPodSel, c, visible, prefetched);
        objc_setAssociatedObject(self, &IPodSeenKey, @YES, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    });
    Class pod = NSClassFromString(@"SBHLibraryCategoryPodIconListView");
    if (!class_addMethod(pod, IPodSel, imp, method_getTypeEncoding(cells)))
        method_setImplementation(class_getInstanceMethod(pod, IPodSel), imp);
    ILOG("smooth: the library's pods rest while it is off screen");
}

static unsigned IWidgetCalls, IWidgetSame;
static void ISameValue(NSString *setter, NSString *getter, BOOL isBool) {
    NSString *cls = @"CHUISWidgetHostViewController";
    Method m = IFind(cls, setter, NO, isBool ? "v20@0:8B16" : "v24@0:8Q16");
    if (!m || !IFind(cls, getter, NO, isBool ? "B16@0:8" : "Q16@0:8")) return;
    IMP old = method_getImplementation(m);
    SEL s = method_getName(m), g = NSSelectorFromString(getter);
    BOOL visibility = [getter isEqualToString:@"visibility"];
    SEL settings = NSSelectorFromString(@"_visibilitySettings");
    if (visibility && ![NSClassFromString(cls) instancesRespondToSelector:settings]) return;
    id block = isBool ? (id)^(id self, BOOL v) {
        IWidgetCalls++;
        if (((BOOL (*)(id, SEL))objc_msgSend)(self, g) == v) { IWidgetSame++; return; }
        ((void (*)(id, SEL, BOOL))old)(self, s, v);
    } : (id)^(id self, unsigned long v) {
        if (++IWidgetCalls % 500 == 0) ILOG("smooth: %u of %u widget host updates changed nothing", IWidgetSame, IWidgetCalls);
        // without settings the getter's 1 does not tell "hidden" from "never set"
        BOOL known = !visibility || (v >= 1 && v <= 3 && ((id (*)(id, SEL))objc_msgSend)(self, settings) != nil);
        if (known && ((unsigned long (*)(id, SEL))objc_msgSend)(self, g) == v) { IWidgetSame++; return; }
        ((void (*)(id, SEL, unsigned long))old)(self, s, v);
    };
    method_setImplementation(m, imp_implementationWithBlock(block));
    ILOG("smooth: %@ only for a new value", setter);
}

static int IInControlCenter;
static void ISmoothControlCenter(void) {
    NSString *cls = @"SBHomeScreenController";
    Method did = IFind(cls, @"_controlCenterDidPresent:", NO, "v24@0:8@16");
    Method will = IFind(cls, @"_controlCenterWillDismiss:", NO, "v24@0:8@16");
    Method add = IFind(cls, @"addIconOcclusionReason:updateVisibleIcons:", NO, "v28@0:8Q16B24");
    Method rem = IFind(cls, @"removeIconOcclusionReason:updateVisibleIcons:", NO, "v28@0:8Q16B24");
    if (!did || !will || !add || !rem) return;
    for (int i = 0; i < 2; i++) {
        Method m = i ? rem : add;
        IMP old = method_getImplementation(m);
        SEL s = method_getName(m);
        method_setImplementation(m, imp_implementationWithBlock(^(id self, unsigned long reasons, BOOL update) {
            if (IInControlCenter > 0 && reasons == 4) return;       // 4 = Control Center
            ((void (*)(id, SEL, unsigned long, BOOL))old)(self, s, reasons, update);
        }));
    }
    for (int i = 0; i < 2; i++) {
        Method m = i ? will : did;
        IMP old = method_getImplementation(m);
        SEL s = method_getName(m);
        method_setImplementation(m, imp_implementationWithBlock(^(id self, id note) {
            IInControlCenter++;
            ((void (*)(id, SEL, id))old)(self, s, note);
            IInControlCenter--;
        }));
    }
    ILOG("smooth: the home screen stays under Control Center");
}

// -[CCUIHeaderPocketView setMode:orientationHint:]: mode 0 (dismissed) releases the status bar, 1 and 2 build a new one.
typedef __attribute__((ns_returns_retained)) id (*IBarInitFn)(__attribute__((ns_consumed)) id, SEL, CGRect, id);
static IBarInitFn IBarInitOld;
static UIView *IBarParked;
static int IBarInMode;
static unsigned IBarReused;

static __attribute__((ns_returns_retained)) id IBarInit(__attribute__((ns_consumed)) id self, SEL sel, CGRect frame, id scene) {
    UIView *bar = IBarParked;
    if (IBarInMode > 0 && bar) {
        IBarParked = nil;
        id has = ((id (*)(id, SEL))objc_msgSend)(bar, NSSelectorFromString(@"windowScene"));
        if (!bar.superview && (!has || has == scene)) {
            bar.transform = CGAffineTransformIdentity;
            bar.frame = frame;
            bar.alpha = 1;
            bar.hidden = NO;
            if (++IBarReused % 50 == 1) ILOG("smooth: Control Center's status bar used again (%u)", IBarReused);
            return bar;
        }
    }
    return IBarInitOld(self, sel, frame, scene);
}

static void ISmoothControlCenterBar(void) {
    NSString *cls = @"CCUIHeaderPocketView";
    Method mode = IFind(cls, @"setMode:orientationHint:", NO, "v32@0:8Q16q24");
    Method get = IFind(cls, @"mode", NO, "Q16@0:8");
    Method bar = IFind(cls, @"statusBar", NO, "@16@0:8");
    Method init = IFind(@"CCUIStatusBar", @"initWithFrame:windowScene:", NO, "@56@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16@48");
    Class barClass = NSClassFromString(@"CCUIStatusBar");
    if (!mode || !get || !bar || !init || ![barClass isSubclassOfClass:[UIView class]] ||
        ![barClass instancesRespondToSelector:NSSelectorFromString(@"windowScene")]) return;
    SEL sMode = method_getName(mode), sGet = method_getName(get), sBar = method_getName(bar), sInit = method_getName(init);
    static void (*oMode)(id, SEL, unsigned long, long);
    oMode = (void *)method_getImplementation(mode);
    IBarInitOld = (IBarInitFn)method_getImplementation(init);
    // the class's own method, never an inherited one
    if (!class_addMethod(barClass, sInit, (IMP)IBarInit, method_getTypeEncoding(init)))
        method_setImplementation(class_getInstanceMethod(barClass, sInit), (IMP)IBarInit);
    method_setImplementation(mode, imp_implementationWithBlock(^(id self, unsigned long m, long hint) {
        if (m == 0 && !IBarParked && ((unsigned long (*)(id, SEL))objc_msgSend)(self, sGet) != 0) {
            id b = ((id (*)(id, SEL))objc_msgSend)(self, sBar);
            if ([b isMemberOfClass:barClass]) IBarParked = b;
        }
        IBarInMode++;
        oMode(self, sMode, m, hint);
        IBarInMode--;
    }));
    ILOG("smooth: Control Center keeps its status bar");
}

static void ISmoothInstall(void) {
    if (ISmooth & 1) ISmoothLinks();
    if (ISmooth & 2) ISmoothPages();
    if (ISmooth & 4) ISmoothLibrary();
    if (ISmooth & 8) {
        ISameValue(@"setPresentationMode:", @"presentationMode", NO);
        ISameValue(@"setAnimationsPaused:", @"areAnimationsPaused", YES);
        ISameValue(@"setContentPaused:", @"isContentPaused", YES);
        ISameValue(@"setVisibility:", @"visibility", NO);
    }
    if (ISmooth & 16) ISmoothControlCenter();
    if (ISmooth & 64) ISmoothControlCenterBar();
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

// ---- Cellular state in the status bar ----
// CommCenter has no Apple baseband here, so SpringBoard's telephony status stays empty. wland talks to the Qualcomm
// modem (QMI) and writes "sim=0 reg=1 bars=3 rat=8 op=Name" to /var/local/cell.bars, then posts org.a71.cell. The same
// data goes into the telephony status domain that every status bar reads: real values only, no card = no card.
// The data network type stays empty: there is no mobile data connection.
#define ICELL_FILE "/var/local/cell.bars"
static NSHashTable *ICellPublishers;      // weak, main thread or under @synchronized
static Class ICellPubClass;
static BOOL ICellPrime;            // see ICellPush

static BOOL ICellRead(int *sim, int *reg, int *bars, char op[64]) {
    char line[160] = "";
    FILE *f = fopen(ICELL_FILE, "r");
    if (!f) return NO;
    BOOL ok = fgets(line, sizeof(line), f) != NULL;
    fclose(f);
    int rat = 0;
    op[0] = 0;
    if (!ok || sscanf(line, "sim=%d reg=%d bars=%d rat=%d", sim, reg, bars, &rat) != 4) return NO;
    char *o = strstr(line, " op=");
    if (o) {
        snprintf(op, 64, "%s", o + 4);
        op[strcspn(op, "\r\n")] = 0;
    }
    return YES;
}

static void ICellSet(id o, NSString *key, id value) {
    @try { [o setValue:value forKey:key]; } @catch (NSException *e) { ILOG("cell: %@: %@", key, e.reason); }
}

// data: STMutableTelephonyStatusDomainData. Service states: 0 no service, 1 searching, 2 service, 3 emergency only.
static void ICellApply(id data) {
    int sim, reg, bars;
    char op[64];
    if (![data respondsToSelector:NSSelectorFromString(@"setSIMOneInfo:")] || !ICellRead(&sim, &reg, &bars, op)) return;
    id info = [[data valueForKey:@"SIMOneInfo"] mutableCopy] ?: [NSClassFromString(@"STMutableTelephonyStatusDomainSIMInfo") new];
    if (!info) return;
    if (ICellPrime) {
        sim = !(sim == 1);
        reg = reg == 1 ? 2 : 1;
        bars = bars == 1 ? 2 : 1;
    }
    BOOL card = sim == 1;
    int state = !card ? 0 : reg == 1 ? 2 : reg == 2 ? 1 : 0;
    NSString *name = !card ? @"No SIM" : state == 2 ? (op[0] ? [NSString stringWithUTF8String:op] : nil)
                           : state == 1 ? @"Searching…" : @"No Service";
    ICellSet(info, @"SIMPresent", @(card));
    ICellSet(info, @"maxSignalStrengthBars", @4);
    ICellSet(info, @"signalStrengthBars", @(state == 2 ? MAX(0, MIN(4, bars)) : 0));
    ICellSet(info, @"serviceState", @(state));
    ICellSet(info, @"cellularServiceState", @(state));
    ICellSet(info, @"serviceDescription", name);
    ICellSet(data, @"SIMOneInfo", info);
    ICellSet(data, @"cellularRadioCapabilityEnabled", @YES);
}

static void ICellRemember(id publisher) {
    BOOL fresh = NO;
    @synchronized (ICellPublishers) {
        if (![ICellPublishers containsObject:publisher]) {
            [ICellPublishers addObject:publisher];
            fresh = YES;
        }
    }
    if (fresh) ILOG("cell: publisher %p", publisher);
}

static void ICellPush(const char *why) {
    NSArray *all;
    @synchronized (ICellPublishers) { all = ICellPublishers.allObjects; }
    if (!all.count) {                      // nobody publishes telephony: do it ourselves
        static id own;
        if (!own) own = [ICellPubClass new];
        if (own) all = @[ own ];
    }
    // systemstatusd outlives SpringBoard and keeps the last state; a publisher sends it only what differs from its own
    // empty start. "No card, 0 bars" is that empty start, so bars of the previous SpringBoard stayed. The first time every
    // field is changed twice: to something else, then to the truth.
    static BOOL primed;
    for (int round = primed ? 1 : 0; round < 2; round++) {
        ICellPrime = round == 0;
        for (id p in all)
            ((void (*)(id, SEL, id))objc_msgSend)(p, NSSelectorFromString(@"updateDataWithBlock:"), ^(id d, void *ctx) {});
    }
    primed = YES;
    int sim = -1, reg = -1, bars = -1;
    char op[64];
    BOOL ok = ICellRead(&sim, &reg, &bars, op);
    ILOG("cell: %s, %lu publisher(s), file %d: sim %d reg %d bars %d", why, (unsigned long)all.count, ok, sim, reg, bars);
}

// The setters live in STStatusDomainPublisher, the parent of every domain's publisher: override them in the telephony
// subclass only.
static BOOL ICellOverride(NSString *name, id (^make)(IMP old, SEL sel)) {
    SEL sel = NSSelectorFromString(name);
    Method m = class_getInstanceMethod(ICellPubClass, sel);
    if (!m) {
        ILOG("cell: no %@", name);
        return NO;
    }
    IMP old = method_getImplementation(m);
    IMP mine = imp_implementationWithBlock(make(old, sel));
    if (!class_addMethod(ICellPubClass, sel, mine, method_getTypeEncoding(m)))
        method_setImplementation(m, mine);
    return YES;
}

static void ICellNote(CFNotificationCenterRef c, void *o, CFNotificationName n, const void *obj, CFDictionaryRef i) {
    ICellPush("modem");
}

static void ICellInstall(void) {
    ICellPubClass = NSClassFromString(@"STTelephonyStatusDomainPublisher");
    if (!ICellPubClass) {
        ILOG("cell: no telephony publisher class");
        return;
    }
    ICellPublishers = [NSHashTable weakObjectsHashTable];
    for (NSString *name in @[ @"setData:withContext:completion:", @"setVolatileData:withContext:completion:" ])
        ICellOverride(name, ^id(IMP old, SEL sel) {
            return ^(id self, id data, id context, id completion) {
                ICellRemember(self);
                id mine = [data mutableCopy];
                if (mine) ICellApply(mine);
                ((void (*)(id, SEL, id, id, id))old)(self, sel, mine ?: data, context, completion);
            };
        });
    for (NSString *name in @[ @"updateDataWithBlock:completion:", @"updateVolatileDataWithBlock:completion:" ])
        ICellOverride(name, ^id(IMP old, SEL sel) {
            return ^(id self, void (^block)(id, void *), id completion) {
                ICellRemember(self);
                void (^both)(id, void *) = ^(id data, void *context) {
                    if (block) block(data, context);
                    ICellApply(data);
                };
                ((void (*)(id, SEL, id, id))old)(self, sel, both, completion);
            };
        });
    for (NSString *name in @[ @"updateDataWithBlock:", @"updateVolatileDataWithBlock:" ])
        ICellOverride(name, ^id(IMP old, SEL sel) {
            return ^(id self, void (^block)(id, void *)) {
                ICellRemember(self);
                void (^both)(id, void *) = ^(id data, void *context) {
                    if (block) block(data, context);
                    ICellApply(data);
                };
                ((void (*)(id, SEL, id))old)(self, sel, both);
            };
        });
    CFNotificationCenterAddObserver(CFNotificationCenterGetDarwinNotifyCenter(), &ICellPublishers, ICellNote,
                                    CFSTR("org.a71.cell"), NULL, CFNotificationSuspensionBehaviorDeliverImmediately);
    [[NSNotificationCenter defaultCenter] addObserverForName:UIApplicationDidFinishLaunchingNotification object:nil
                                                       queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification *n) {
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 5 * NSEC_PER_SEC), dispatch_get_main_queue(), ^{ ICellPush("start"); });
    }];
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
        ISmooth = (long)INum(p, @"Smooth", ISmooth);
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
            ISmoothInstall();
            if (!p[@"CellState"] || [p[@"CellState"] boolValue]) ICellInstall();
        } @catch (NSException *e) {
            ILOG("install: %@", e);
        }
        ILOG("active: pill %.2fx%.2f at %.2f pt on %.0f pt", IIslandW, IIslandH, IIslandTop, IScreenW);
    }
}
