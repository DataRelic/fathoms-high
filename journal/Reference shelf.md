[← Fathoms High](../README.md)　·　[On the workbench](README.md)

# Reference shelf

These are some of the things I looked at while making the film, and the questions I took back to the workbench. The external links here are for further reading. None of them needs to be open to run the screening.

## How do you draw a voice?

[Ben Burtt’s conversation with Animation World Network](https://www.awn.com/news/burtt-talks-wall-e) led me to think about sound design as casting. I wanted the whistle in the clouds and the instrument on the tower to be mistaken for one another, just once. Both take a moment to find the pitch. The horn has a noisy attack and some brass behind it. Purl glides up from below, goes a fraction sharp and settles, with a little ocarina in the tone. The [voice instruments](../source/score/calls.py) are playable in the same score as the strings.

[Tonko House’s notes on *The Dam Keeper*](https://www.tonkohouse.com/projects/dam-keeper-short) gave me a useful question about the beginning. Could you tell what a character cared about from the way they did an ordinary job? I let Pip do a whole watch call before anything surprising happened.

[The artists behind the light in *Klaus*](https://www.cartoonbrew.com/feature-film/how-klaus-draws-on-centuries-old-artistic-principles-to-push-2d-animation-forward-182325.html) sent me back to the boundary between light and shade. With Pip I kept the fluff along the bright edge. On the other side of the picture, a single broad reflection has to describe the curve of Purl’s cheek.

![Early test of the material contrast between felt and fired porcelain](stills/together_a.png)

## What would the wings do?

The [Cornell Lab’s Atlantic Puffin guide](https://www.allaboutbirds.org/guide/Atlantic_Puffin/id) was a silhouette check. Short wings, a deep bill and feet that are always going to arrive a little ahead of the rest of the bird. Pip is a toy, so the important part was keeping those proportions legible even under a winter hat.

I went back to the [NOAA Fisheries humpback profile](https://www.fisheries.noaa.gov/species/humpback-whale) for the length of the pectoral fins and the way one part of the silhouette carries into the next. The [National Wildlife Federation’s flying fish](https://www.nwf.org/Educational-Resources/Wildlife-Guide/Fish/Flying-Fish) suggested a second kind of movement. I took the wide, spread fins of a gliding fish and gave them little brass hinges.

[Craig Reynolds on steering](https://www.red3d.com/cwr/papers/1999/gdc99steer.html) and [Alberto Luceño Ros and Jeff Sullivan on staging crowds](https://cdn.disneyanimation.com/uploads/publications/SIGGRAPH_2025_The_Art_of_Crowds_Animation.pdf) helped with two different scales of the same problem. One fish needs space to turn. The whole group has to read as a single gesture from the other side of town.

## Could the tower really play it?

[Ignaz Bruder’s barrel organ at The Met](https://www.metmuseum.org/art/collection/search/501786) and [Winkel’s Componium at the Musical Instruments Museum in Brussels](https://www.mim.be/index.php/en/collection-piece/componium) are marvellous examples of how to store a piece of music in three dimensions. The Componium can even vary a theme. For Whistler’s Reach I chose a fixed phrase. A harp note’s pitch tells me where to put a pin along the cylinder. Its start time tells me how far around the barrel to turn it. The [flywheel](../source/film/clockwork.py) uses an involute profile, with [this account of gear geometry](https://www.tec-science.com/mechanical-power-transmission/involute-gear/calculation-of-involute-gears/) beside the drawing board.

![First separation of the luminous rings from the brass instrument](stills/flux.png)

## Where does the light stop?

[Guerrilla’s volumetric cloud study](https://www.guerrilla-games.com/read/the-real-time-volumetric-cloudscapes-of-horizon-zero-dawn) and [Sébastien Hillaire’s notes on atmosphere and clouds](https://media.contentapi.ea.com/content/dam/eacom/frostbite/files/s2016_pbs_frostbite_sky_clouds.pdf#page=35) were particularly useful for thinking about layers of density and the cost of following sunlight through them.

The sky here has its own [volume renderer](../source/post/tide.glsl). It knows where the lens is, which way it is looking, how far away the set is, and what is moving during the exposure. [Blender’s render passes](https://docs.blender.org/manual/en/5.2/render/layers/passes.html) carry information out of the 3D scene. I used [He, Sun and Tang’s guided image filtering paper](https://people.csail.mit.edu/kaiming/publications/eccv10guidedfilter.pdf) when working on the meeting point of soft and sharp edges.

## The players

I composed the music for this project. The orchestral recordings behind it deserve a credit of their own. Thank you to Sam Gossner, Versilian Studios, the performers and contributors to these two collections.

| Library | What I reached for | Exact source and terms |
|:--|:--|:--|
| [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) | Bowed and plucked strings, brass, winds, piano and percussion | [Session revision](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) · [CC0 1.0](https://github.com/sgossner/VSCO-2-CE/blob/440300901dfe9275fd84e0b7763af1f8443ae62e/LICENSE) |
| [Versilian Community Sample Library](https://github.com/sgossner/VCSL) | Ocarina, glass, bells and smaller percussion | [Session revision](https://github.com/sgossner/VCSL/tree/c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e) · [CC0 1.0](https://github.com/sgossner/VCSL/blob/c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e/LICENSE) |

The [library inventory](../assets/music/manifest.json) lists the 2,056 WAVs available to the session, together with each library’s readme and licence. The bank stays on the production machine. The finished recordings travel with the film. The CC0 dedications above apply to those source libraries.

One final listening test caught something the studio mix could never have revealed. The whole recording played, but a jump straight to the quietest part of the last chord could leave a browser unable to find its place. I used the [FLAC seek table specification](https://www.rfc-editor.org/rfc/rfc9639.html#section-8.5) to put an index inside each of the four concert recordings. The [album printer](../source/tools/album.py) checks both the music and the jumps.

## The piano page

The [written part](../audio/The%20Watch%20Call/The%20Watch%20Call.mei) uses [MEI](https://music-encoding.org/guidelines/v5/MEI_Guidelines_v5.0.pdf). [Verovio](https://book.verovio.org/installing-or-building-from-sources/python.html) engraved it. The printed part and the one you can play in the browser share the same page. The lettering, the little portraits and the compass devices were drawn for the film.

[Back to the screening](../README.md)
