/*
 * caimg: lists CoreAnimation's compressed images in a process, and repeats the call that turns each into a port.
 *
 *   caimg PID
 *
 * backboardd refuses SpringBoard's first commit with "CompressedImage port is MACH_PORT_NULL!". Offsets read from
 * QuartzCore of iOS 26 (this build only): vtable 0x1ee98c720; +0x70 data, +0x78 length, +0xa8 levels, +0xb0 format,
 * +0xbc cached port. The encoder asks for mach_make_memory_entry_64(length, data, READ | VM_COPY | USE_DATA_ADDR).
 * The target is only read; a port made here is given back.
 */
#include <mach/mach.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define VTABLE          0x1ee98c720ull
#define CACHE_BASE      0x180000000ull
#define ADDR(x)         ((x) & 0x7fffffffffull)
#define CHUNK           (1u << 20)

extern kern_return_t mach_vm_region_recurse(vm_map_read_t, mach_vm_address_t *, mach_vm_size_t *, natural_t *,
    vm_region_recurse_info_t, mach_msg_type_number_t *);
extern kern_return_t mach_vm_read_overwrite(vm_map_read_t, mach_vm_address_t, mach_vm_size_t, mach_vm_address_t,
    mach_vm_size_t *);
extern kern_return_t mach_vm_page_range_query(vm_map_read_t, mach_vm_offset_t, mach_vm_size_t, mach_vm_address_t,
    mach_vm_size_t *);
extern const void *_dyld_get_shared_cache_range(size_t *length);

static kern_return_t
region(task_t task, mach_vm_address_t *at, mach_vm_size_t *size, vm_region_submap_info_data_64_t *info)
{
	natural_t depth = 0;
	for (;;) {
		mach_msg_type_number_t n = VM_REGION_SUBMAP_INFO_COUNT_64;
		kern_return_t kr = mach_vm_region_recurse(task, at, size, &depth, (vm_region_recurse_info_t)info, &n);
		if (kr != KERN_SUCCESS || !info->is_submap || depth >= 8) {
			return kr;
		}
		depth++;
	}
}

static void
show(task_t task, uint64_t at, const uint8_t *o)
{
	uint64_t data, len;
	uint32_t w[8], levels, format, port, flags, refs;
	memcpy(&refs, o + 0x08, 4);
	memcpy(&flags, o + 0x0c, 4);
	memcpy(w, o + 0x10, sizeof(w));
	memcpy(&data, o + 0x70, 8);
	memcpy(&len, o + 0x78, 8);
	memcpy(&levels, o + 0xa8, 4);
	memcpy(&format, o + 0xb0, 4);
	memcpy(&port, o + 0xbc, 4);
	printf("0x%llx: refs %u flags 0x%x [%u %u %u %u %u %u] data 0x%llx length 0x%llx levels %u format %u port 0x%x\n",
	    (unsigned long long)at, refs, flags, w[0], w[1], w[2], w[3], w[4], w[5], (unsigned long long)data,
	    (unsigned long long)len, levels, format, port);
	mach_vm_address_t ra = data;
	mach_vm_size_t rs = 0;
	vm_region_submap_info_data_64_t info;
	kern_return_t kr = region(task, &ra, &rs, &info);
	if (kr == KERN_SUCCESS) {
		printf("  region 0x%llx-0x%llx prot %d/%d tag %u share %u pager %u offset 0x%llx%s\n", (unsigned long long)ra,
		    (unsigned long long)(ra + rs), info.protection, info.max_protection, info.user_tag, info.share_mode,
		    info.external_pager, (unsigned long long)info.offset, ra > data ? " (data is not mapped)" : "");
	}
	memory_object_size_t size = len;
	mach_port_t entry = MACH_PORT_NULL;
	kr = mach_make_memory_entry_64(task, &size, data, (vm_prot_t)0x300001, &entry, MACH_PORT_NULL);
	printf("  memory entry: 0x%x (%s) size 0x%llx\n", kr, mach_error_string(kr), (unsigned long long)size);
	if (entry != MACH_PORT_NULL) {
		mach_port_deallocate(mach_task_self(), entry);
	}
	if (port != MACH_PORT_NULL) {
		mach_port_type_t type = 0;
		kr = mach_port_type(task, port, &type);
		printf("  cached port: 0x%x type 0x%x\n", kr, type);
	}
}

int
main(int argc, char **argv)
{
	setvbuf(stdout, NULL, _IOLBF, 0);
	if (argc != 2) {
		fprintf(stderr, "usage: caimg PID\n");
		return 1;
	}
	task_t task = MACH_PORT_NULL;
	kern_return_t kr = task_for_pid(mach_task_self(), atoi(argv[1]), &task);
	if (kr != KERN_SUCCESS) {
		fprintf(stderr, "caimg: task_for_pid 0x%x (%s)\n", kr, mach_error_string(kr));
		return 1;
	}
	size_t cache = 0;
	uint64_t slide = (uint64_t)(uintptr_t)_dyld_get_shared_cache_range(&cache) - CACHE_BASE;
	uint64_t want = VTABLE + slide;
	uint8_t *buf = malloc(CHUNK + 0x100);
	unsigned found = 0;
	unsigned long long scanned = 0;
	printf("slide 0x%llx, vtable 0x%llx\n", (unsigned long long)slide, (unsigned long long)want);
	mach_vm_address_t at = 0;
	mach_vm_size_t size = 0;
	for (unsigned n = 0; n < 200000 && at < (1ull << 39); n++, at += size) {
		vm_region_submap_info_data_64_t info;
		if (region(task, &at, &size, &info) != KERN_SUCCESS) {
			break;
		}
		if ((info.protection & 3) != 3) {
			continue;
		}
		for (mach_vm_size_t off = 0; off < size; off += CHUNK) {
			/* malloc reserves gigabytes: read only the windows that have a page in memory or in the compressor */
			static int disp[CHUNK / 4096];
			mach_vm_size_t count = (size - off < CHUNK ? size - off : CHUNK) / vm_page_size, got = 0;
			if (mach_vm_page_range_query(task, at + off, count * vm_page_size, (mach_vm_address_t)(uintptr_t)disp,
			    &count) == KERN_SUCCESS) {
				bool used = false;
				for (mach_vm_size_t i = 0; i < count; i++) {
					used |= (disp[i] & (VM_PAGE_QUERY_PAGE_PRESENT | VM_PAGE_QUERY_PAGE_PAGED_OUT)) != 0;
				}
				if (!used) {
					continue;
				}
			}
			mach_vm_size_t ask = size - off < CHUNK + 0x100 ? size - off : CHUNK + 0x100;
			if (mach_vm_read_overwrite(task, at + off, ask, (mach_vm_address_t)(uintptr_t)buf, &got) != KERN_SUCCESS) {
				continue;
			}
			scanned += got;
			for (mach_vm_size_t i = 0; i + 0xc8 <= got && i < CHUNK; i += 16) {
				uint64_t v;
				memcpy(&v, buf + i, 8);
				if (ADDR(v) == ADDR(want)) {
					show(task, at + off + i, buf + i);
					found++;
				}
			}
		}
	}
	printf("%u compressed images, %llu MiB read\n", found, scanned >> 20);
	return 0;
}
