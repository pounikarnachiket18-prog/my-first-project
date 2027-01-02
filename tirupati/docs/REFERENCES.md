# References per asset, and how accurate each one is

Everything on screen is 3D geometry rendered in Blender. Photographs were used to look at, never as textures or backplates.
Photos are on Wikimedia Commons under the file names given; check each file page for its author before reusing a photo.

| Asset | Code | References used | Licence of reference |
|---|---|---|---|
| Hills and all terrain | `terrain.py` | AWS Terrain Tiles (Terrarium) elevation, about 13 m per sample at this latitude; Sentinel-2 L2A scene S2B 44PLA, 16 Feb 2025 | open data; "Contains modified Copernicus Sentinel data 2025" |
| Red cliff bands and forest | `terrain.py` | "SV Zoo Park Rd" views of the Tirumala ridge; AkasaGanga.JPG | Commons |
| Roads, footpath, building outlines, tank outline | `geo.py`, `assets.py` | Overture Maps 2026-12-16.0 (OpenStreetMap-derived) | ODbL, (c) OpenStreetMap contributors |
| Main gopuram, front mandapam with Tirunamam, domed pavilions, blue panel, outer wall | `temple.py` | Tirumala 090615.jpg; Tirumala Temple 989.jpg; Tirumala Venkateswara temple entrance 09062015.JPG; Tirumala temple 231.jpg | CC BY-SA 4.0 |
| Ananda Nilayam Vimana | `temple.py` `vimana()` | Tirumala Anand nilayam 34534 / 430 / 978.jpg; Tirumala Tirupati.jpg; Tirumala gopurams.JPG | CC BY-SA 4.0, CC BY-SA 2.0, PD |
| Swami Pushkarini | `assets.py` `pushkarini()` | SriVari Pushkarini; Varahaswamy Temple, Tirumala series | Commons |
| Alipiri gopuram and street | `shots.py` `s02` | Alipiri Padala mandapam-Gopuram Tirupati.jpg; Alipiri entrance way.JPG | Commons |
| Stairway, blue covered sections, railings | `assets.py` `Stairs` | Alipiri footpath series on Commons | Commons |
| Akasa Ganga | `shots.py` `s10` | AkasaGanga.JPG | PD |
| Papavinasanam spouts | `shots.py` `s10b` | Papavinasanam series on Commons | Commons |
| Silathoranam | `assets.py` `silathoranam()` | Silathoranam series on Commons | Commons |
| Srivari laddu | `interior.py` `laddu_lib()` | Tirupati laddu, tirupati , andhra pradesh- DSC 0004.jpg | CC BY-SA 4.0 |
| Surfaces and skies | `assets/tex` (fetched by `fetch_tex.py`) | Poly Haven | CC0 |

## Accurate to real data
- Shape of the hills, course of both ghat roads and the Alipiri footpath, position of every named place, outlines of Tirumala's buildings, temple orientation and footprint, tank outline.

## Modelled from photographs (representative, not surveyed)
- **Temple exterior.** Arrangement, colours and proportions follow the photos and published sizes, but this is **not a survey-grade reconstruction**. Individual sculptures are generic figures, not copies of the real ones. The inner courtyards seen from above are simplified, because few photographs of them exist.
- **Akasa Ganga, Papavinasanam, Silathoranam.** Right place and character; the exact rock shapes are modelled by eye. Water volume represents the wet season.
- **Ghat road.** The line is real. No open aerial photo was found, so parapets and markings follow roadside photos.

- **Kalyanakatta, laddu counters, Annaprasadam hall** (`interior.py`). The activity is real: barbers on a raised ledge, laddu trays at counters, free meals on banana leaves in very large halls. The halls themselves are **not copies of the real rooms**, because no usable photos of the interiors could be downloaded.

- **Festival dress** (`festive.py`). The real gopuram is white and the Vimana gold; that is unchanged underneath. Flower garlands, silks, shamiana cloth, flags, parasols and muggu are added in the spirit of the annual Brahmotsavam, when the temple, tank and mada streets are decorated and lit ([The Hans India](https://thehansindia.com/andhra-pradesh/9-day-srivari-brahmotsavams-begin-568794)). The exact patterns and light colours are **our design**, not a copy of one year's decoration.

- **Inside the temple and the deity** (`sanctum.py`). Photography is not allowed inside, so this is an **artist's depiction**, labelled as such on screen. The form follows traditional iconography (gold crown, broad Tirunamam, chakra and conch, one hand in blessing and one at the thigh, flower garlands), and the order of silver door, golden door and sanctum follows published descriptions from general knowledge. Hall sizes, carving and decoration are our own. The original brief excluded this; it was added at the user's later request.

- **Alipiri check post** (`checkpost.py`). Position, 75 x 52 m size and angle are the mapped "Toll Gate" footprint. The [13 lanes](https://www.deccanchronicle.com/southern-states/andhra-pradesh/ttd-planning-dedicated-bus-lanes-at-alipiri-to-ease-tirumala-traffic-rush-1955899), [luggage scanning and vehicle checks](https://gotirupati.com/?p=64959) and the nearby [Garuda statue with folded hands](https://www.wikiwand.com/en/articles/Tirumala_ghat_roads) come from published descriptions (search summaries, not site photos). The roof, towers, booths, machines, uniforms, sign wording and the exact place of the Garuda are our own design.

## Invented

- Temple town (`tirtham.py`): the buildings around the temple keep their real positions and footprints, but their look (pillared mandapams, tiled roofs, striped walls, shrine tops, lamp pillars, gardens) is our design. Many real blocks there are plain lodges. The small shrine tops on the temple's cloister roofs are also decoration.
- Festival (`mela.py`, `fair.py`): the market lanes, toy shop, cotton-candy and balloon sellers, light panels, chariot, arches, crowds and fireworks are staging and design, not a record of the real plaza. The arch names a real festival (Srivari Brahmotsavam); the layout is ours. Every person is invented. The crying is synthesised.
- Darshan queue (`qline.py`): the horseshoe Vaikuntam Queue Complex has its real footprint and position. The lane plan, railings, sheds, signs and every person are staging; no reference photo could be checked for them.
- Painted gopuram (`surya.py`): an artist's tower in Tirupati town, in the style of a photo the client sent. That photo appears to show the Meenakshi Amman temple in Madurai, so the tower is not named as any real temple. The sun passing through the windows is staged.

- Every pilgrim, including the elder in the close-up (`pilgrims.py`), is invented and not based on a real person. Large crowds walking across the toll plaza, and the "Welcome to Tirumala" sign on its far side, are staging for the film.
- **Alipiri bazaar street.** The gopuram is based on photos; the shops, their names and the blocks around them are made up in a South Indian style. Building heights in both towns are estimated.
- Pilgrims, vehicles and their positions.

The inner sanctum, the deity and darshan are deliberately not shown.
