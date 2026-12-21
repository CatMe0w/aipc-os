STUBS = tools/opennboot/stub tools/aipc-ddr-init/stub tools/ak7802-nand-dump-min/stub

all: baremetal stubs

baremetal:
	$(MAKE) -C baremetal

stubs:
	for d in $(STUBS); do $(MAKE) -C $$d || exit 1; done

kernel:
	./kernel/build.sh

sdcard:
	./sdcard/build.sh

clean:
	$(MAKE) -C baremetal clean
	for d in $(STUBS); do $(MAKE) -C $$d clean || exit 1; done

.PHONY: all baremetal stubs kernel sdcard clean
