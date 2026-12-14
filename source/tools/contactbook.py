"""The printed exposure for each scene in the two edits."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'source'))
from editorial import TAKES,POST

PRINTS=(
    31, 153, 255, 325, 379, 457, 519, 650,
    737, 797, 866, 942, 1027, 1115, 1246, 1296,
    1397, 1491, 1666, 1684, 1789, 1858, 1884, 1984,
    2084, 2156, 2203, 2384, 2622, 2725, 2804, 2846,
    3038, 3143, 3176, 3323, 3379, 3428, 3516, 3619,
    3712, 3850, 4020, 4201, 4259, 4348, 4480, 4616,
    4855, 4925, 5040, 6290, 6478, 6539, 6695, 6889,
)
HERO={t.name:f for t,f in zip((*TAKES,*POST),PRINTS,strict=True)}
for t in (*TAKES,*POST):
    if HERO[t.name] not in t:
        raise ValueError('Choose an exposure inside '+t.name)

# The working numbers also identify the editable scenes. Publication titles
# can change without breaking those links.
NOTES={
  1: ('Pressure', 'The first sound belongs to the needle. Watch the narrow bar of light move over the glass as the camera rises.'),
  2: ('Last light', 'At the back of the harbour a little red tram crosses the arches. It has a film of its own.'),
  3: ('Webbed', 'I wanted to hear the shape of a walk before we met the walker. A bassoon does the introductions.'),
  4: ('On duty', 'Pip takes the job terribly seriously. The loose end of that hat has other ideas.'),
  5: ('Pedals', 'The brass studs gave the soles somewhere to land. Each pedal follows the weight of the foot above it.'),
  6: ('The call', 'B flat leaps up to G and slips back to F. The fourth note will have to come from somewhere else.'),
  7: ('Listen', 'One wing stays up. Just how long can you leave a little bird hanging on the end of a phrase?'),
  8: ('Double take', 'The eyes get there first. The beak, the wool and the bobble take turns catching up.'),
  9: ('The bank', 'I liked the idea that the first sign of a very large animal might be something as fragile as a soap bubble.'),
  10: ('Breach', 'The clarinet comes through the cloud bank with Purl. Look for a second, very small sunset in the bubbles.'),
  11: ('Purl', 'A piece of blue porcelain with a night sky fired into the glaze. The flippers let light through at the edges.'),
  12: ('An introduction', 'There is enough room at the edge of the gallery for a very formal bow. Just.'),
  13: ('Copycat', 'Two different bodies have to tell the same joke. Watch the angle of Pip’s beak and the line of Purl’s back.'),
  14: ('Round and round', 'Once Purl starts circling, the horizon can tip too. The red hat is a good place to find your bearings.'),
  15: ('The tickle', 'Hold the bubble over Purl’s head for one breath too many. The trouble starts in the nose.'),
  16: ('Hat trick', 'I kept this frame for the hat. It appears to have left the bird in perfect working order.'),
  17: ('Was that you?', 'The last of the bounce drains away. The same little whistle now sounds like a question.'),
  18: ('No one', 'Take the tower out of the frame and let the call draw a circle in the empty air.'),
  19: ('Lonely', 'Three lights on a strand of gold. The empty place by the last one is the shape of the note we’re missing.'),
  20: ('Compass', 'Find the same star among the stitches. The little metal rim carries the eye across the cut.'),
  21: ('Something bigger', 'Pip has an idea. A long reach for a small stop is enough to turn the whole building into an instrument.'),
  22: ('Full steam', 'The dial fills the frame for the second time. This time the glass gives way and we go through.'),
  23: ('The works', 'There is a score inside the music box. Pins on the turning barrel lift the fingers in the order the notes are played.'),
  24: ('Bellows', 'Seen from the shaft, the bellows look like petals. The first breath runs outwards from the star.'),
  25: ('Open', 'Keep an eye on the rims as the horns unfold. They catch the light one after the other, like a row of footlights.'),
  26: ('Play', 'All that machinery and it still comes down to two feet. The pedals are the same ones we saw at sunset.'),
  27: ('The instrument', 'Here the camera changes hands. It starts with Pip and leaves the gallery in the company of a single note.'),
  28: ('Over the roofs', 'The previous shot is still going. This part of the flight was exposed separately so we could spend more time on the fast-moving air.'),
  29: ('Dark', 'After the biggest sound in the film so far, a very long way to see and very little to hear.'),
  30: ('A different way', 'Back to eye level. The space between the two of them has become small enough to cross on foot.'),
  31: ('Whisper', 'Turn the beak a fraction, hold the eyes open and let the little catch in the music do the rest.'),
  32: ('Together', 'The surface gives a little where the beak rests. The points of light travel out from there, just under the glaze.'),
  33: ('One note', 'That long E flat belongs to another voice. I wanted you to hear the answer before you saw who gave it.'),
  34: ('What was that?', 'A tiny cut for a very big sound. Leave enough of the sky in view to see where they are looking.'),
  35: ('The eye', 'The light in the eye is the actual lamp, still turning. Inside it are two very small figures on the other side of the story.'),
  36: ('Atlas', 'Carry the reflection through the cut. It takes a little while for the face to fit into the picture.'),
  37: ('Look', 'A glance back at the bird before going. I think this is where they know they’re friends.'),
  38: ('A leap', 'The little trail of light stays behind for a moment so you can see the whole curve of the leap.'),
  39: ('Found', 'Purl presses in. Atlas closes her eye. For a few beats the two of them share one long, unbroken curve.'),
  40: ('Return', 'Atlas lifts her head and the goldfins rise with her. The tower has suddenly become very small.'),
  41: ('Slipstream', 'The fish bank into the wake in little groups. Their wings flash as they turn towards the moon.'),
  42: ('Two in the current', 'Drop to the level of the chimneys. Between the two tails the tune passes from the bottom of the orchestra to the top.'),
  43: ('Head over heels', 'When the town goes over, follow the two bright lines. They keep the path of the calf legible through the roll.'),
  44: ('Once more', 'The same distance as the greeting, with the orchestra pared back to the sound of a room.'),
  45: ('A gift', 'The bubble comes back. This time Purl has put something inside it.'),
  46: ('Keep it', 'The tips of both wings have to find the same tiny patch of wool. The feathers fold and spread as they come to rest.'),
  47: ('Farewell', 'The gallery is on the left again. I wanted to stay with Pip until it was almost impossible to make out the two departing shapes.'),
  48: ('The returning tide', 'The tune rises a whole tone. Far beyond the tower, one family has found its place among hundreds of moving lights.'),
  49: ('Together again', 'Eight streams of goldfins find the points of a compass. Listen to the harp as the last forty-eight marks settle round the edge.'),
  50: ('One last watch', 'The lights in the sky line up with the brass marks on the pin. The watch call has finally become a conversation.'),
  51: ('Fathoms High', 'The letters were drawn for the film. Leave the last little bit of sky to Pip.'),
  91: ('Sky post', 'The little red tram from the harbour has a brass key on the roof and one very important letter on board.'),
  92: ('Dot', 'A stamp, a seal and a wink. There’s a tiny compass on Dot’s cap, too.'),
  93: ('The dispatch', 'The letter has to clear the window before the pleats can open. A very small orchestra takes a very deep breath.'),
  94: ('Air mail', 'Stay close behind the wax seal. In the rush of light you can catch a familiar face on the gallery.'),
  95: ('Admit one', 'Two half-moons cut into the paper, a red stub and a place in the front row. This one is for you.'),
}
if set(NOTES)!={int(k[:2]) for k in HERO}:
    raise ValueError('Every exposure needs a camera note')
