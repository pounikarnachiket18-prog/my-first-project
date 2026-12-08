"""Word-by-word centre captions for v5, like the reference: one capitalised word at a time.
Default timing: the reference narration beats (docs/voiceover_script_v5.md), each line's words spread over its
slot by length.  When the user's voice-over arrives, re-time from it.  Writes video/public/jcb5/captions.json."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
LINES = [
    (0.0, 2.0, "You can never learn too many skills."),
    (2.0, 3.2, "Let's learn one today."),
    (3.2, 5.0, "Let's learn how to operate an excavator. This is the safety lock lever."),
    (5.0, 8.2, "This is the left control lever, operated with the left hand."),
    (8.2, 13.0, "The two travel controls in the middle can be operated by hand, or by foot."),
    (13.0, 17.9, "The two plates beside them are just for resting your feet. They have no mechanical function."),
    (17.9, 22.4, "Next is the throttle dial, and below it, the push-button starter. No key needed."),
    (22.4, 26.4, "This part is the boom, this is the arm, and this is the bucket."),
    (26.4, 28.1, "Now let's learn to operate it."),
    (28.1, 30.5, "First, climb into the cab and start the excavator."),
    (30.5, 32.6, "Press the start button once to power on,"),
    (32.6, 35.4, "then press and hold it for three to five seconds."),
    (35.4, 39.4, "When you hear the engine roar, the excavator has started."),
    (39.4, 42.2, "Next, turn the throttle clockwise to about halfway."),
    (42.2, 45.4, "Ready to start digging? Not yet."),
    (45.4, 52.6, "First, rotate the safety lock lever 90 degrees. Only then will the controls respond."),
    (52.6, 55.2, "Push the left lever to the left to rotate the cab left,"),
    (55.2, 56.6, "push it right to rotate right."),
    (56.6, 59.0, "The tracks don't move when the cab rotates."),
    (59.0, 60.8, "Pull the lever back to bring the arm in,"),
    (60.8, 62.4, "push it forward to extend the arm."),
    (62.4, 65.4, "Those are the basic functions of the left lever."),
    (65.4, 66.4, "Now the travel controls."),
    (66.4, 69.4, "Push both forward to move ahead,"),
    (69.4, 72.2, "pull both back to reverse."),
    (72.2, 74.4, "Push only the left one forward to turn right,"),
    (74.4, 77.2, "only the right one forward to turn left."),
    (77.2, 81.0, "Hands busy? The foot pedals work exactly the same way."),
    (81.0, 83.3, "Next, the right control lever. Pull it back"),
    (83.3, 85.9, "to raise the boom."),
    (85.9, 88.4, "Push it forward to lower the boom."),
    (88.4, 90.8, "Push it right to dump the bucket, left to curl it in."),
    (90.8, 94.0, "Machine moving too slowly?"),
    (94.0, 96.4, "Look at the turtle icon on the display."),
    (96.4, 98.4, "Tap it to switch to the rabbit."),
    (98.4, 102.0, "Rabbit means high speed, turtle means low speed."),
    (102.0, 105.8, "And that's how you operate an excavator. Have you mastered the basics yet?"),
]
out = []
for a, b, s in LINES:
    words = [w for w in re.findall(r"[A-Za-z0-9'\-]+", s)]
    wts = [len(w) + 2.5 for w in words]
    tot = sum(wts); t = a + 0.05; span = (b - a) * 0.94
    for w, k in zip(words, wts):
        d = span * k / tot
        out.append({"w": w[0].upper() + w[1:], "a": round(t, 3), "b": round(t + d, 3)})
        t += d
p = os.path.join(HERE, '..', '..', 'video', 'public', 'jcb5', 'captions.json')
json.dump(out, open(p, 'w'))
print(len(out), 'words ->', os.path.normpath(p))
