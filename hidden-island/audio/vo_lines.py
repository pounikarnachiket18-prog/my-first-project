"""Every spoken line of part one: (voice, shot, seconds into it, seconds free, tone, words). The lines that are also written on screen use the same words.
python3 vo_lines.py   checks that each line fits, and writes vo_script.txt (film order, then one block per voice)"""
import re, os, reel
N, C, F, Y = 'NARRATOR', 'CAPTAIN', 'FIRST OFFICER', 'YOUNG SAILOR'
WHO = {N: 'the captain, years later: older, calm, close to the microphone', C: 'deep and controlled; shouts only where marked', F: 'the assistant captain: precise, frightened underneath', Y: 'early twenties, quick, easily scared'}
L = [(N, 'chart', 0, 7.3, 'warm', 'We were sailing home. A big crew, a good ship, and everyone had work to do.'),
(N, 'sunset', .3, 9, 'warm, slow', 'That evening the sea turned to gold. I remember thinking... nothing could go wrong.'),
(C, 'north', .3, 2.7, 'calm', 'Steady. Keep her north.'),
(N, 'gather', .8, 9, 'darker', 'But in the morning, the wind changed. Small waves at first. Then bigger ones.'),
(Y, 'roughen', .6, 3.8, 'shouting', "Captain! Something's happening out there!"),
(N, 'birth', 1.2, 5.3, 'low', 'Then the sky came down to touch the sea.'),
(F, 'ots', .5, 3.3, 'shouting', "Captain! It's coming straight at us!"),
(C, 'fight', 1.6, 3.7, 'shouting, straining', "Hold on! I won't let her go!"),
(Y, 'cannonrun', .1, 3, 'shouting', 'Look out! The cannon is loose!'),
(F, 'pound', 2.8, 1.8, 'shouting', "She's breaking apart!"),
(F, 'swing_west', .1, 2.8, 'shouting', "Captain! We're being pulled west!"),
(Y, 'faces', .4, 2.1, 'whispering, terrified', 'Captain... look up.'),
(C, 'lip', 3.0, .9, 'shouting', 'Brace!'),
(N, 'drone', .8, 5.6, 'quiet, broken', 'The storm broke our ship. And then... it carried us away.'),
(N, 'wake', 2.4, 2.1, 'quiet', 'Day one. We are alive.'),
(C, 'cmpface', .4, 2, 'shocked, quiet', "No... that can't be right."),
(C, 'flagwest', .5, 2.4, 'low', 'North is gone. We drift west.'),
(C, 'run_to', .6, 3, 'shouting', 'Wake up! Wake up, my friend!'),
(F, 'shaken', 2.9, 2, 'weak', 'Captain...? Are we alive?'),
(C, 'orders', .5, 3.3, 'loud, firm', 'To your places! We need wood.'),
(C, 'mapview', .6, 3, 'firm', 'Find me land. Any land.'),
(F, 'mark', .2, 1.8, 'puzzled', "There's one mark..."),
(F, 'mark', 2.1, 3, 'slow, uneasy', 'The Abandoned Island.'),
(C, 'navface', .4, 2.2, 'low', 'Abandoned... why?'),
(N, 'bow', 1, 7, 'very quiet', 'The fog hid everything. For hours, nobody said a word.'),
(Y, 'land', 1.6, 2.4, 'shouting, amazed', 'Land! Land ahead!'),
(F, 'clasp', .4, 2.4, 'laughing with relief', 'We made it, Captain!'),
(N, 'bigisle', .7, 6.4, 'full of wonder', 'It was the biggest island I had ever seen. And it was waiting for us.'),
(C, 'hole', 2.3, 2.1, 'grim', 'The ship has a great hole.'),
(C, 'order2', .6, 2.2, 'firm', 'Lower the spare boat.'),
(N, 'board', 1.5, 9, 'calm', 'A few of us went ashore. Only for wood. That was the plan.'),
(F, 'tracks', .8, 3, 'low', 'Captain... footprints.'),
(Y, 'gasp', .4, 2, 'gasping', 'Someone has been here!'),
(C, 'command', .5, 2.9, 'firm', 'Together. Follow me.'),
(N, 'prints', .5, 4.3, 'low', 'The footprints went into the forest. So did we.'),
(Y, 'creatures', .7, 3, 'whispering', 'What... are those?'),
(F, 'stops', 1.0, 2.8, 'confused', 'They just... stop.'),
(C, 'lookround', 1.8, 3.4, 'whispering', 'Where did you go?'),
(C, 'alert_', .5, 2.8, 'low', 'Stay alert. Something is strange.'),
(C, 'hurry', .1, 3.7, 'quick, firm', 'Find tall trees. Take the wood. Then we leave.'),
(C, 'uneasy', .2, 4.3, 'low', 'This island is strange. I feel... something is watching us.'),
(C, 'sundown', .5, 3.5, 'tired', 'The sun is going. We camp here.'),
(N, 'camp', .8, 6, 'warm, then uneasy', 'We ate. We even laughed. And then... we heard it.'),
(C, 'watch_order', .5, 3.8, 'firm', 'We sleep. One keeps watch. Two hours each.'),
(C, 'wakeup', 1.0, 2.8, 'firm', 'Everyone up. We keep moving.'),
(Y, 'fallen', .6, 3.2, 'relaxed', "It's only a fallen tree."),
(F, 'rears', .8, 2.6, 'whispering, terrified', 'That is not a tree.'),
(C, 'chase', .1, 2.2, 'shouting', 'Run! Run!'),
(C, 'passes', .7, 2.5, 'barely whispering', "Don't move."),
(C, 'pitorder', .4, 2.1, 'firm', 'We leave this island. Now.'),
(F, 'climbout', .3, 2.6, 'straining', 'Give me your hand!'),
(N, 'gale', .4, 2.6, 'quiet', 'Day two. Back to the ship.'),
(F, 'again', .7, 4.8, 'out of breath', "Captain... we've been here before."),
(N, 'nightwalk', .5, 2.7, 'quiet', 'Day three. We are not alone.'),
(Y, 'dash', .2, 3.3, 'shouting, happy', "The ship! We're here! We're here!"),
(N, 'gone', 2.4, 2.5, 'empty', 'Day six. The ship is gone.'),
(Y, 'horror', .7, 3.1, 'crying', 'Where is it? Where is our ship?'),
(C, 'console', 3.0, 2.5, 'gentle, steady', 'Do not panic. We will find a way.'),
(C, 'back', .4, 2.8, 'firm', 'Find the footprints we saw.'),
(N, 'lights', .2, 2.4, 'quiet', 'Day seven. Follow the lights.'),
(Y, 'sign', .8, 2.8, 'reading slowly', 'This... side?'),
(N, 'wholeisle', .6, 6.2, 'dark', 'The island knew every step we took. And it was leading us somewhere.'),
(F, 'farhut', 1.8, 1.9, 'reading, uneasy', 'You have been there.'),
(N, 'hut', 2.6, 2.8, 'quiet', 'Day eight. We found the hut.'),
(C, 'atdoor', 3.0, 2.3, 'low', 'Let us go inside.'),
(Y, 'face', .8, 4.5, 'whispering, shaking', "Captain... that's your hat."),
(N, 'diary', .4, 5.2, 'slow', 'It was my handwriting. But I had not written it yet.'),
(N, 'card', .3, 3, 'almost a whisper', 'Part two... is already written.')]
if __name__ == '__main__':
    code = {N: 'N', C: 'C', F: 'F', Y: 'Y'}; k = dict.fromkeys(code, 0); rows = []; last = 0
    for v, s, d, free, tone, w in L:
        t = reel.at(s, d); k[v] += 1; n = sum(max(1, len(re.findall('[aeiouy]+', re.sub(r'(?<=[^aeiouyl])e\b', '', x.lower())))) for x in re.findall(r"[A-Za-z']+", w)); need = n/5.2+.28*len(re.findall(r'\.\.\.|[.,!?](?= )', w))
        if t < last: print('OVERLAP', w)
        if need > free: print(f'TIGHT {need:.1f} > {free}', w)
        if t+free > reel.END: print('past the end', w)
        last = t+free; rows.append((f'{code[v]}{k[v]}', v, t, free, tone, w))
    o = ['THE ISLAND NOBODY WAS SUPPOSED TO FIND - PART 1', 'Words in [brackets] say how to speak. Do not read them aloud.', '', 'FILM ORDER', '']
    o += [f'{int(t//60)}:{t%60:04.1f}  {i:4s}{v:14s}[{tone}] {w}   (up to {free:g} s)' for i, v, t, free, tone, w in rows]
    for v in code: o += ['', '', f'{v} - {WHO[v]}', ''] + [f'{i}  [{tone}] {w}' for i, a, t, free, tone, w in rows if a == v]
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vo_script.txt'), 'w').write('\n'.join(o)+'\n'); print(len(rows), 'lines', k)
