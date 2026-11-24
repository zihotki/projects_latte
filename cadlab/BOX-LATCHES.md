# FDM box latch catalog

Choose the closure separately from the lid fit. Use the lid rim to locate
the two halves. Keep a direct load path from the lid catch into the box.
For a spring latch, check that the spring can return the catch after the
lid seats. For a slide or toggle, give each end of travel a defined stop.
Keep the print orientation and the load direction of each part in mind.

| Reference | Mechanism and details to use |
| --- | --- |
| [Jonas’s push-button box](https://makerworld.com/en/models/2106697-box-with-push-button-print-in-place-many-sizes) | A guided button and separate printed spring. Insert the button from above, then slide the spring in. The symmetrical version has a print-in-place hinge. Use the two-piece design when the spring needs its own material or print orientation. |
| [Fletch’s hotend case](https://makerworld.com/en/models/3515310-hotend-storage-case-h2-x2-p2) | A recessed button plus a separate transport slider. Both springs are printed and a cover retains the parts. Keep a detent light enough to move with the intended filament. Fletch removed the click grooves after some filaments caused sticking. |
| [michu293’s Universal Latching Box](https://makerworld.com/en/models/1981569-universal-latching-box-parametric) | One or two snap-in spring catches on the front. Set the position of two catches so that the user can reach both. Each catch needs full engagement when the lid seats. |
| [Surrey Homeware’s pill case](https://makerworld.com/en/models/1628954-deluxe-pill-box-print-in-place-seven-day) | A compliant push tab releases the small catch in each hinged compartment. All pieces print together. Use this compact layout for light closures. The maker describes the case as unsuitable for drops. |
| [HugoWhite’s OneBlade Slim case](https://www.reddit.com/r/functionalprint/comments/1lgw5e2/i_took_your_feedback_and_made_a_slim_edition_of/) | A face behind the button cams the lid up about 4 mm during release. The maker reports that the latch spring is unloaded with the lid shut. Match the lift cam to the button stroke. |
| [Fleetwood’s parametric storage box](https://makerworld.com/en/models/1832500-parametric-storage-box) | A lid hook snaps into a recess in the base and opens by pulling the lid. Set closing ramp, release ramp, and hook thickness separately. Fleetwood thickened the hook after earlier versions broke. |
| [Print-in-place over-center clamp box](https://makerworld.com/en/models/2435156-waterproof-latch-sealed-boxes-print-in-place) | Two levers pull the lid down over an optional TPU gasket. Give the pivot and catch enough material to carry sustained clamping load. The reference uses removable supports. |
| [Dean Menhennet’s dual toggle case Mk II](https://makerworld.com/en/models/2256251-custom-size-box-case-with-dual-toggle-latches-mkii#profileId-2457737) | Two external toggles close against the lid tabs. Adjust how tight the toggles pull in small increments. The maker reports that excess preload can split the retaining tab at a layer boundary. |
| [BPMurphy’s sliding-latch box](https://makerworld.com/en/models/2040922-box-with-sliding-latch#profileId-2201893) | A narrow thumb slider travels sideways at the lid seam. The reference uses metal fasteners for the hinge and to assemble the two-piece slider. For an all-printed case, carry lid load through the guides and use a printed stop to retain the slider. |
| [FreshPrintsBA’s storage case](https://makerworld.com/en/models/3130236-parametric-print-in-place-storage-case#profileId-3532471) | A wide front clasp pivots away from the base and engages a raised lid catch. The clasp, case, and hinge print together. Check the clasp’s swing and keep its finger access clear of the case wall. |
| [Edgar A’s parametric print-in-place box](https://makerworld.com/en/models/737594-parametric-print-in-place-box#profileId-669723) | An all-printed thumb slider stays on the base when the lid is open. It travels sideways to engage or clear a short lid catch. Edgar specifies at most 0.20 mm layer height for his hinge. |

The [hinged box example](projects/hinged-box/model.py) has a pull-to-open
snap catch and an all-printed slide lock. Both use the same locating rim
and print-in-place conical hinges. Feed the slider into the open end of
the base dovetail while the lid is open. Snap the printed stop into the
front of the guide to close the entry. Slide the latch over the lid catch
to lock the box. Slide it clear of the catch before you open the lid.
