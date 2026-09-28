"""
Step 2: language gate. Does Jev read Hindi/Hinglish lecture text and English summaries well enough to be worth testing?

    python experiments/jev_test/gate.py

A. Synthetic (labels known by construction, written for this test, not taken from any pipeline output):
   12 lecture-style snippets, each in Hinglish Devanagari (the way these auto captions look) and in English.
   One Choice per snippet over 12 concept labels. Measures accuracy per language.
B. Real units (no labels needed): for every non-offtopic unit of the prepared video, one Choice over the chapter's
   subtopics + NEW from (1) Muse's English summary + concepts and (2) the unit's raw Hindi caption text.
   Measures how often the two readings agree (consistency, not accuracy).

Pass rules, fixed before running:
   English synthetic accuracy >= 10/12                      -> Jev may be used on English summaries
   Hindi synthetic accuracy >= 9/12 AND real agreement >= 60% -> Jev may be used on raw Hindi text (boundary variant)
"""

import json

from common import JevClient, save, load, spent, CURRENT_RUN, patch_embeddings

LABELS = {
    "rest_motion_frame": "Rest and motion are relative; depends on the frame of reference",
    "distance_displacement": "Distance (path length) versus displacement (straight-line change in position)",
    "average_speed": "Average speed = total distance / total time",
    "instantaneous_velocity": "Velocity at one instant, dx/dt as the limit of a small time interval",
    "acceleration": "Acceleration as rate of change of velocity, its unit and sign",
    "vt_graph_area": "Area under a velocity-time graph gives displacement",
    "free_fall": "Motion of a body falling under gravity alone, acceleration g",
    "galileo_odd_numbers": "Galileo's law: distances in successive equal intervals from rest are in the ratio 1:3:5",
    "stopping_distance": "Distance a vehicle travels after the brakes are applied, v^2 / 2a",
    "reaction_time": "Reaction time measured by catching a falling ruler",
    "relative_velocity": "Velocity of one body as seen from another moving body",
    "offtopic": "Not physics teaching: motivation, personal stories, channel promotion, breaks",
}

SNIPPETS = [
    ("rest_motion_frame",
     "देखो बच्चों, एक ही चीज किसी के लिए रेस्ट में और किसी के लिए मोशन में हो सकती है, ट्रेन में बैठा आदमी अपने दोस्त के लिए रेस्ट में है पर बाहर खड़े आदमी के लिए मोशन में, ये सब रेफरेंस फ्रेम पर डिपेंड करता है",
     "Look, the same object can be at rest for one person and moving for another: a man sitting in a train is at rest for his friend but moving for someone standing outside; it all depends on the frame of reference"),
    ("distance_displacement",
     "अगर कोई 3 किलोमीटर ईस्ट जाता है फिर 4 किलोमीटर नॉर्थ, तो उसने टोटल 7 किलोमीटर चला पर स्टार्टिंग और एंडिंग पॉइंट के बीच सीधी लाइन 5 किलोमीटर है, यही डिस्प्लेसमेंट है",
     "If someone walks 3 km east and then 4 km north, he walked 7 km in total but the straight line between the starting and ending points is 5 km; that is the displacement"),
    ("average_speed",
     "पहला आधा रास्ता 40 की स्पीड से और बाकी आधा 60 से, तो एवरेज स्पीड 50 नहीं होगी, टोटल डिस्टेंस को टोटल टाइम से डिवाइड करना पड़ेगा",
     "The first half of the way at 40 and the other half at 60: the average speed is not 50, you must divide the total distance by the total time"),
    ("instantaneous_velocity",
     "किसी एक पर्टिकुलर इंस्टेंट पर वेलोसिटी चाहिए तो डेल्टा x बाय डेल्टा t की लिमिट लो जब डेल्टा t जीरो की तरफ जाए, यानी dx बाय dt",
     "If you need the velocity at one particular instant, take the limit of delta x over delta t as delta t goes to zero, that is dx by dt"),
    ("acceleration",
     "वेलोसिटी जितनी तेजी से बदल रही है उसे एक्सेलरेशन बोलते हैं, इसकी यूनिट मीटर पर सेकंड स्क्वायर है और वेलोसिटी कम हो रही हो तो ये नेगेटिव होगा",
     "How fast the velocity changes is called acceleration; its unit is metre per second squared and it is negative when the velocity decreases"),
    ("vt_graph_area",
     "वेलोसिटी टाइम ग्राफ बनाओ, उसके नीचे जो एरिया आएगा ना, वो हमें डिस्प्लेसमेंट देगा, ट्रेपेजियम का एरिया निकाल लो",
     "Draw the velocity-time graph; the area that comes under it gives us the displacement, just find the area of the trapezium"),
    ("free_fall",
     "बॉल को ऊंचाई से छोड़ दिया, एयर रेजिस्टेंस नेग्लेक्ट करो, तो वो सिर्फ ग्रेविटी की वजह से g यानी 9.8 मीटर पर सेकंड स्क्वायर से नीचे गिरेगी",
     "A ball is dropped from a height; neglect air resistance, and it falls only because of gravity with g, that is 9.8 metre per second squared"),
    ("galileo_odd_numbers",
     "रेस्ट से गिरती हुई चीज पहले सेकंड, दूसरे सेकंड और तीसरे सेकंड में जो दूरी तय करती है वो एक है तीन है पांच के रेशियो में होती है",
     "A body falling from rest covers distances in the first, second and third seconds that are in the ratio one to three to five"),
    ("stopping_distance",
     "गाड़ी चल रही है और ड्राइवर ने ब्रेक लगाया, तो रुकने से पहले गाड़ी कितनी दूरी तय करेगी, वो v स्क्वायर बाय टू a होगी, स्पीड डबल तो दूरी चार गुना",
     "The car is moving and the driver brakes; how far the car travels before it stops is v squared by 2a, double the speed and the distance becomes four times"),
    ("reaction_time",
     "अपने दोस्त को बोलो रूलर पकड़ने के लिए, तुम अचानक रूलर छोड़ दो, जितने सेंटीमीटर रूलर गिरा उससे उसका रिएक्शन टाइम निकल आएगा",
     "Tell your friend to catch the ruler, you suddenly let the ruler go, and from how many centimetres the ruler fell you get his reaction time"),
    ("relative_velocity",
     "दो ट्रेन एक ही डायरेक्शन में चल रही हैं, एक 60 से और दूसरी 40 से, तो पहली ट्रेन में बैठे आदमी को दूसरी ट्रेन 20 की स्पीड से पीछे जाती दिखेगी",
     "Two trains are moving in the same direction, one at 60 and the other at 40; to a man sitting in the first train the second one appears to go back at 20"),
    ("offtopic",
     "मेरे एक दोस्त के बोर्ड्स में 96 परसेंट आए थे, बहुत मेहनत की थी उसने, तुम भी करो, और हां चैनल को सब्सक्राइब कर लेना, बेल आइकन दबा देना",
     "A friend of mine got 96 percent in the boards, he worked very hard, you should too, and yes, subscribe to the channel and press the bell icon"),
]


def unit_hindi_text(unit, windows):
    """Raw caption text of the windows overlapping the unit, markers removed, capped to 6,000 characters."""
    import re
    txt = " ".join(w["text"] for w in windows if w["start"] < unit["end"] and w["end"] > unit["start"])
    return re.sub(r"\[\d+:\d{2}:\d{2}\]", " ", txt)[:6000]


def main():
    from typesafe_sdk import Choice
    CURRENT_RUN[0] = "gate"
    jev = JevClient("gate")

    # --- A. synthetic ---
    res_a = {}
    for lang, col in (("hindi", 1), ("english", 2)):
        qs = {f"s{i}": Choice(instructions=f"Which concept is taught in `snippets.s{i}`?", criteria=LABELS)
              for i in range(len(SNIPPETS))}
        state = {"snippets": {f"s{i}": s[col] for i, s in enumerate(SNIPPETS)}}
        ans = jev.ask(f"gate synthetic {lang}", state, qs)
        rows = [{"truth": s[0], "choice": ans[f"s{i}"].choice, "confidence": round(ans[f"s{i}"].confidence, 3)}
                for i, s in enumerate(SNIPPETS)]
        res_a[lang] = {"correct": sum(r["truth"] == r["choice"] for r in rows), "n": len(rows), "rows": rows}
        print(f"A {lang}: {res_a[lang]['correct']}/{len(rows)}")

    # --- B. real units: English summary vs raw Hindi ---
    idx, units, windows = load("snapshot/index.json"), load("snapshot/units.json"), load("snapshot/windows.json")
    subs = idx["subs"]
    crit = {s["key"]: (f"{s['topic_name']} > {s['name']}" if s["name"] != s["topic_name"] else s["name"]) for s in subs}
    crit["NEW"] = "None of these: the lecture part teaches something not in this list"
    todo = [(k, u) for k, u in enumerate(units) if u["type"] != "offtopic"]
    en_state = {"parts": {f"u{k}": {"summary": u["summary"], "concepts": u["keywords"]} for k, u in todo}}
    en = {}
    for b in range(0, len(todo), 30):
        qs = {f"u{k}": Choice(instructions=f"Which chapter subtopic does lecture part `parts.u{k}` teach?", criteria=crit)
              for k, _ in todo[b:b + 30]}
        en.update(jev.ask("gate real english", en_state, qs))
    hi = {}
    for k, u in todo:  # one request per unit: the Hindi text is the whole state
        q = {f"u{k}": Choice(instructions="Which chapter subtopic does this lecture transcript (Hindi/Hinglish) teach?",
                             criteria=crit)}
        hi.update(jev.ask("gate real hindi", unit_hindi_text(u, windows), q))
    rows_b = [{"unit": k, "start": u["start"], "end": u["end"], "summary": u["summary"],
               "english": en[f"u{k}"].choice, "english_conf": round(en[f"u{k}"].confidence, 3),
               "hindi": hi[f"u{k}"].choice, "hindi_conf": round(hi[f"u{k}"].confidence, 3)} for k, u in todo]
    agree = sum(r["english"] == r["hindi"] for r in rows_b) / max(1, len(rows_b))
    print(f"B agreement English-summary vs raw-Hindi: {agree:.0%} over {len(rows_b)} units")

    verdict = {
        "english_ok": res_a["english"]["correct"] >= 10,
        "hindi_ok": res_a["hindi"]["correct"] >= 9 and agree >= 0.60,
    }
    save("gate.json", {"synthetic": res_a, "real": {"agreement": agree, "rows": rows_b}, "verdict": verdict,
                       "calls": jev.calls})
    print("verdict", verdict, f"spent so far ${spent():.4f}")


if __name__ == "__main__":
    patch_embeddings()
    main()
