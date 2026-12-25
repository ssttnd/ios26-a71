/*
 * cainfo: prints what CoreAnimation's render server (backboardd) knows, as text. Read only.
 *
 *   cainfo [FLAGS [PID]]     FLAGS: hex, default ffffffff (everything); PID: only this process, default 0 = all
 *
 * char *CARenderServerGetInfo(mach_port_t server, uint32_t pid, uint64_t flags), read from QuartzCore of iOS 26:
 * server 0 = the default one, the answer is a malloc'ed string.
 */
#include <dlfcn.h>
#include <mach/mach.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int
main(int argc, char **argv)
{
	uint64_t flags = argc > 1 ? strtoull(argv[1], NULL, 16) : 0xffffffffull;
	uint32_t pid = argc > 2 ? (uint32_t)strtoul(argv[2], NULL, 10) : 0;
	void *qc = dlopen("/System/Library/Frameworks/QuartzCore.framework/QuartzCore", RTLD_NOW);
	if (qc == NULL) {
		fprintf(stderr, "cainfo: %s\n", dlerror());
		return 1;
	}
	char *(*get)(mach_port_t, uint32_t, uint64_t) =
	    (char *(*)(mach_port_t, uint32_t, uint64_t))dlsym(qc, "CARenderServerGetInfo");
	if (get == NULL) {
		fprintf(stderr, "cainfo: no CARenderServerGetInfo\n");
		return 1;
	}
	char *text = get(MACH_PORT_NULL, pid, flags);
	if (text == NULL) {
		fprintf(stderr, "cainfo: the render server gave no answer\n");
		return 2;
	}
	fwrite(text, 1, strlen(text), stdout);
	fputc('\n', stdout);
	free(text);
	return 0;
}
