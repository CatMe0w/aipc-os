STUBS = tools/opennboot/stub tools/aipc-ddr-init/stub tools/ak7802-nand-dump-min/stub
ZIMAGE ?= kernel/build/zImage

all: baremetal stubs

baremetal:
	$(MAKE) -C baremetal

stubs:
	for d in $(STUBS); do $(MAKE) -C $$d || exit 1; done

kernel:
	./kernel/build.sh

sdcard:
	ZIMAGE=$(ZIMAGE) ./sdcard/build.sh

clean:
	$(MAKE) -C baremetal clean
	for d in $(STUBS); do $(MAKE) -C $$d clean || exit 1; done

.PHONY: all baremetal stubs kernel sdcard clean
