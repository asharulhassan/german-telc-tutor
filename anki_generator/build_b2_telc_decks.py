#!/usr/bin/env python3
"""
Build 6 B2 Telc decks (Redemittel and Vocab separate for each part):
1. Speaking Teil 2 Redemittel  2. Speaking Teil 2 Vocab (from theme decks)
3. Speaking Teil 3 Redemittel  4. Speaking Teil 3 Vocab
5. Writing Beschwerde Redemittel  6. Writing Beschwerde Vocab

Output: anki_output/speaking_teil2_redemittel.tsv, speaking_teil2_vocab.tsv, ...
Same column format: German_Front, English_Word, HTML_Back, Theme_Tag, Level_Tag
"""
import csv
import os

OUTPUT_DIR = "anki_output"
LEVEL_TAG = "B2"

def back(german, english):
    return (
        f"<b>ENGLISH TRANSLATION:</b> {english}<br><br> "
        f"<b>EXAM-FOCUSED SENTENCE:</b><br> {german}<br> "
        f"<i>{english}</i><br><br>"
    )


# —— 1. SPEAKING TEIL 2: DISKUSSION ——
# Den Text zusammenfassen / Partner fragen / Meinung äußern / Erfahrungen
SPEAKING_TEIL2 = [
    ("Die Überschrift des Textes ist „…“ [Phrase]", "The heading of the text is '...'"),
    ("Der Titel des Textes lautet „…“ [Phrase]", "The title of the text is '...'"),
    ("Der Text handelt von … [Phrase]", "The text is about ..."),
    ("Der Text handelt von der Frage, ob es gut/schlecht ist, wenn … [Phrase]", "The text is about the question of whether it is good/bad when ..."),
    ("Der Text handelt davon, dass … [Phrase]", "The text deals with the fact that ..."),
    ("In dem Text geht es um die Frage, ob … [Phrase]", "In the text, it's about the question of whether ..."),
    ("In dem Text geht es um das Thema … [Phrase]", "In the text, it's about the topic ..."),
    ("Im Text steht, dass … [Phrase]", "It says in the text that ..."),
    ("Der Autor sagt / schreibt, dass … [Phrase]", "The author says / writes that ..."),
    ("Was denkst / meinst / findest du? [Phrase]", "What do you think / mean / find?"),
    ("Was ist deine Meinung zu dem Thema? [Phrase]", "What is your opinion on the topic?"),
    ("Wie siehst du das? [Phrase]", "How do you see that?"),
    ("Was sagst du dazu? [Phrase]", "What do you say to that?"),
    ("Siehst du das auch so? [Phrase]", "Do you see it that way too?"),
    ("Siehst du das anders? [Phrase]", "Do you see it differently?"),
    ("Stimmst du mir zu? [Phrase]", "Do you agree with me?"),
    ("Würdest du mir zustimmen? [Phrase]", "Would you agree with me?"),
    ("Was denkst du darüber? [Phrase]", "What do you think about that?"),
    ("Ich finde / denke / glaube / meine, dass … [Phrase]", "I find / think / believe / mean that ..."),
    ("Meiner Meinung nach ist es gut / schlecht / wichtig, dass … [Phrase]", "In my opinion, it is good / bad / important that ..."),
    ("Meiner Ansicht nach ist es gut, wenn … [Phrase]", "In my view, it is good when ..."),
    ("Meiner Meinung nach sollte man … [Phrase]", "In my opinion, one should ..."),
    ("Ich bin der Meinung, dass … [Phrase]", "I am of the opinion that ..."),
    ("Für mich ist es richtig / falsch, dass … [Phrase]", "For me, it is right / wrong that ..."),
    ("Auf der einen Seite … auf der anderen Seite … [Phrase]", "On the one hand ... on the other hand ..."),
    ("Einerseits …, andererseits … [Phrase]", "On the one hand ..., on the other hand ..."),
    ("Mich stört es, wenn … [Phrase]", "It bothers me when ..."),
    ("Ein Vorteil / Nachteil ist, dass … [Phrase]", "An advantage / disadvantage is that ..."),
    ("Zwar ist es richtig, dass …, aber … [Phrase]", "It is true that ..., but ..."),
    ("Ich bin davon überzeugt, dass … [Phrase]", "I am convinced that ..."),
    ("Ich kann mir vorstellen, dass … in Zukunft … [Phrase]", "I can imagine that ... in the future ..."),
    ("Ich würde mir wünschen, dass … [Phrase]", "I would wish that ..."),
    ("Ich verstehe nicht, warum … [Phrase]", "I don't understand why ..."),
    ("Ich finde es schade, dass … [Phrase]", "I find it a pity that ..."),
    ("Hast du Erfahrungen mit dem Thema? [Phrase]", "Do you have experience with the topic?"),
    ("Wie ist das in deinem Heimatland? [Phrase]", "How is that in your home country?"),
    ("In meinem Heimatland ist es ähnlich wie in Deutschland. [Phrase]", "In my home country, it is similar to in Germany."),
    ("In meinem Heimatland ist es anders als in Deutschland. Bei uns … [Phrase]", "In my home country, it is different than in Germany. With us ..."),
    ("Ich habe die Erfahrung gemacht, dass … [Phrase]", "I have had the experience that ..."),
    ("Aus Erfahrung kann ich sagen, dass … [Phrase]", "From experience, I can say that ..."),
    ("Ich habe einmal erlebt, dass … [Phrase]", "I once experienced that ..."),
    ("Ich persönlich habe mit dem Thema noch keine Erfahrungen, aber … [Phrase]", "Personally, I have no experience with the topic yet, but ..."),
    ("In meiner Kindheit habe ich … [Phrase]", "In my childhood, I have ..."),
    ("In meiner Familie … [Phrase]", "In my family ..."),
    ("Ich habe gehört / gelesen, dass … [Phrase]", "I have heard / read that ..."),
]

# —— 2. SPEAKING TEIL 3: PROBLEMLÖSUNG (Planung) ——
# Aufgabe nennen / Vorschlagen / Auf Partner eingehen / Zustimmen / Widersprechen / Abschluss
SPEAKING_TEIL3 = [
    ("Wie du weißt, sollen wir zusammen … planen. [Phrase]", "As you know, we should plan ... together."),
    ("Unsere Aufgabe ist es, … zu planen. [Phrase]", "Our task is to plan ..."),
    ("Wir sollen gemeinsam … organisieren. [Phrase]", "We should organize ... together."),
    ("Ich finde / denke / meine, dass … [Phrase]", "I find / think / believe that ..."),
    ("Meiner Meinung nach sollten wir … [Phrase]", "In my opinion, we should ..."),
    ("Ich schlage vor, dass wir … [Phrase]", "I suggest that we ..."),
    ("Mein Vorschlag ist, dass wir … [Phrase]", "My suggestion is that we ..."),
    ("Es wäre gut, wenn wir … [Phrase]", "It would be good if we ..."),
    ("Meine Idee wäre, dass wir … [Phrase]", "My idea would be that we ..."),
    ("Ich hätte da eine Idee. Wir könnten … [Phrase]", "I have an idea. We could ..."),
    ("Ich würde gut finden, wenn wir … [Phrase]", "I would find it good if we ..."),
    ("Was meinst / sagst du dazu? [Phrase]", "What do you think / say about that?"),
    ("Was hältst du davon? [Phrase]", "What do you think of that?"),
    ("Was ist deine Meinung? [Phrase]", "What is your opinion?"),
    ("Was schlägst du vor? [Phrase]", "What do you suggest?"),
    ("Hast du einen (anderen) Vorschlag? [Phrase]", "Do you have another suggestion?"),
    ("Hast du eine (bessere) Idee? [Phrase]", "Do you have a better idea?"),
    ("Bist du einverstanden damit, wenn wir …? [Phrase]", "Do you agree with that, if we ...?"),
    ("Was hältst du davon, wenn wir …? [Phrase]", "What do you think of that, if we ...?"),
    ("Was brauchen wir noch? [Phrase]", "What else do we need?"),
    ("Was ist noch wichtig? [Phrase]", "What else is important?"),
    ("Was müssen wir noch planen? [Phrase]", "What else do we need to plan?"),
    ("Was müssen wir noch beachten? [Phrase]", "What else do we need to consider?"),
    ("Das ist eine gute Idee. [Phrase]", "That's a good idea."),
    ("Das ist ein guter Vorschlag / Plan. [Phrase]", "That's a good suggestion / plan."),
    ("Ich bin (ganz) deiner Meinung. [Phrase]", "I (completely) agree with you."),
    ("Ich bin der gleichen Meinung wie du. [Phrase]", "I am of the same opinion as you."),
    ("Ich stimme dir zu. [Phrase]", "I agree with you."),
    ("Du hast Recht. [Phrase]", "You are right."),
    ("Das sehe ich auch so. [Phrase]", "I see it that way too."),
    ("Das können wir so machen. [Phrase]", "We can do it like that."),
    ("Nein, ich halte das für keine gute Idee. [Phrase]", "No, I don't think that's a good idea."),
    ("Ich bin nicht deiner Meinung. [Phrase]", "I don't agree with you."),
    ("Ich sehe das anders als du. [Phrase]", "I see that differently than you."),
    ("Da muss ich dir widersprechen. [Phrase]", "I have to disagree with you there."),
    ("Ich habe einen besseren Vorschlag. [Phrase]", "I have a better suggestion."),
    ("Ich habe eine bessere Idee. [Phrase]", "I have a better idea."),
    ("Ich glaube nicht, dass das funktioniert. [Phrase]", "I don't believe that will work."),
    ("Es wäre (vielleicht) besser, wenn wir … [Phrase]", "It would (perhaps) be better if we ..."),
    ("Denkst du nicht, dass es besser wäre, wenn wir …? [Phrase]", "Don't you think it would be better if we ...?"),
    ("Ich bezweifle, dass das funktioniert. [Phrase]", "I doubt that will work."),
    ("Ich fasse noch einmal zusammen, was wir geplant haben: … [Phrase]", "To summarize once again what we have planned: ..."),
    ("Unser Plan ist also … [Phrase]", "So our plan is ..."),
    ("Wir machen also Folgendes: … [Phrase]", "So we will do the following: ..."),
    ("Wir können uns am Wochenende treffen und alles noch einmal genauer besprechen. [Phrase]", "We can meet on the weekend and discuss everything in more detail once again."),
]

# —— 3. WRITING TEIL 3: BESCHWERDEBRIEF ——
# Ausdrücke für Ärger / Persönliche Einschätzung / Bitten oder verlangen / Redemittel Beschwerdebrief
WRITING_BESCHWERDE = [
    ("Das lehne ich ab. [Phrase]", "I refuse that."),
    ("Das ist doch Unsinn! [Phrase]", "That's nonsense!"),
    ("Es kann nicht angehen, dass … [Phrase]", "It is unacceptable that ..."),
    ("Es kann nicht wahr sein, dass … [Phrase]", "It can't be true that ..."),
    ("Das ist wirklich sehr ärgerlich. [Phrase]", "That is really very annoying."),
    ("Ihr Service hat mich sehr enttäuscht. [Phrase]", "Your service has disappointed me greatly."),
    ("Das war vielleicht / total blöd! [Phrase]", "That was really / totally stupid!"),
    ("Ich habe mich so geärgert. [Phrase]", "I was so annoyed."),
    ("Zu meinem Bedauern musste ich feststellen, dass … [Phrase]", "To my regret I had to note that ..."),
    ("Mit dem / der / den … war ich auch nicht zufrieden. [Phrase]", "I was not satisfied with the ... either."),
    ("Das finde ich ungeheuerlich, … [Phrase]", "I find that outrageous, ..."),
    ("Das finde ich unangemessen, … [Phrase]", "I find that inappropriate, ..."),
    ("Das halte ich für eine Frechheit, … [Phrase]", "I consider that impertinent, ..."),
    ("Ich würde mir wünschen, dass … [Phrase]", "I would wish that ..."),
    ("Ich möchte Sie auffordern, dass Sie mir ab sofort … [Phrase]", "I would like to call upon you to ... from now on."),
    ("Ich erwarte, dass … [Phrase]", "I expect that ..."),
    ("Bitte bestätigen Sie mir schriftlich, dass … [Phrase]", "Please confirm to me in writing that ..."),
    ("Meine Forderung lautet deshalb, dass … [Phrase]", "My demand therefore is that ..."),
    ("Ich möchte mich mal bei Ihnen informieren. [Phrase]", "I would like to inquire with you."),
    ("Ich möchte mich hiermit über (Ihr / Ihren / Ihre …) beschweren. [Phrase]", "I would like to complain herewith about (your ...)."),
    ("Aufgrund Ihrer Anzeige habe ich mich für … entschieden. [Phrase]", "On the basis of your advertisement I decided on ..."),
    ("Leider entsprachen die Angaben in Ihrer Anzeige / Ihrem Prospekt nicht der Wirklichkeit. [Phrase]", "Unfortunately the details in your advertisement / brochure did not correspond to reality."),
    ("In der Anzeige stand, dass …, aber in Wirklichkeit … [Phrase]", "The advertisement said that ..., but in reality ..."),
    ("Ich möchte Sie auch darauf hinweisen, dass … [Phrase]", "I would also like to point out to you that ..."),
    ("Ich musste zu meinem Bedauern feststellen, dass … [Phrase]", "I had to note to my regret that ..."),
    ("Sie können sich vorstellen, wie enttäuscht ich war. [Phrase]", "You can imagine how disappointed I was."),
    ("Das war natürlich eine große Enttäuschung für mich. [Phrase]", "That was of course a great disappointment for me."),
    ("Deshalb erwarte ich, dass Sie mir einen Teil der Kosten zurückerstatten / dass Sie mir Schadenersatz leisten. [Phrase]", "I therefore expect you to refund part of the costs to me / to pay me compensation."),
    ("Sollten Sie sich innerhalb von … Tagen/Wochen nicht bei mir melden, werde ich die Angelegenheit einem Anwalt übergeben. [Phrase]", "Should you not contact me within ... days/weeks, I will refer the matter to a lawyer."),
    ("Sollten Sie sich nicht bei mir melden, werde ich einen Anwalt einschalten. [Phrase]", "Should you not contact me, I will involve a lawyer."),
    ("Sollten Sie sich nicht bei mir melden, werde ich weitere rechtliche Schritte einleiten. [Phrase]", "Should you not contact me, I will take further legal steps."),
]


# Keywords (German + English) to pull cards from existing theme decks into each B2 deck.
# Card is included if any keyword appears in the front (column 0) or English (column 1).
TEIL2_KEYWORDS = (
    "meinung", "opinion", "diskut", "discuss", "argument", "vorteil", "nachteil", "advantage", "disadvantage",
    "zustimm", "agree", "erfahrung", "experience", "thema", "topic", "text", "autor", "author", "überschrift",
    "frage", "question", "antwort", "answer", "kommunikation", "communication", "ansicht", "view", "überzeug",
    "standpunkt", "position", "kritik", "criticism", "einwand", "objection", "widerspruch", "disagree",
    "gefühle", "feelings", "gesellschaft", "society", "debatte", "debate", "kontroverse", "controvers",
)

TEIL3_KEYWORDS = (
    "plan", "vorschlag", "suggest", "idee", "idea", "organisier", "organize", "aufgabe", "task",
    "gemeinsam", "together", "besprech", "discuss", "termin", "appointment", "treffen", "meeting",
    "einverstanden", "agree", "widersprech", "disagree", "abmachen", "arrange", "vereinbar",
    "reise", "travel", "ausflug", "excursion", "veranstaltung", "event", "sport", "ausstellung",
    "was brauchen wir", "was müssen wir", "was ist wichtig", "what else",
)

BESCHWERDE_KEYWORDS = (
    "beschwer", "complaint", "enttäusch", "disappoint", "forderung", "demand", "erwart", "expect",
    "aufforder", "request", "anwalt", "lawyer", "schadenersatz", "compensation", "rückerstatt", "refund",
    "kunde", "customer", "service", "reklamation", "reklamier", "reklam", "zurückgeben", "return",
    "kosten", "cost", "rechnung", "invoice", "brief", "letter", "schreiben", "write", "antwor",
    "lehnen", "reject", "akzeptier", "accept", "zufrieden", "satisfied", "ärger", "anger",
    "bestätig", "confirm", "rechtlich", "legal", "anwalt",
)


def read_theme_tsvs():
    """Load all theme_01..theme_24 TSV rows. Return list of (path, rows)."""
    result = []
    for f in sorted(os.listdir(OUTPUT_DIR)):
        if not f.startswith("theme_") or not f.endswith(".tsv"):
            continue
        # theme_01 .. theme_24 only (exclude theme_25 Exam Ready)
        num_part = f[6:8]  # "01", "02", ...
        if not num_part.isdigit() or int(num_part) > 24:
            continue
        path = os.path.join(OUTPUT_DIR, f)
        try:
            with open(path, "r", encoding="utf-8", newline="") as fp:
                reader = csv.reader(fp, delimiter="\t", quotechar='"')
                rows = [row for row in reader if len(row) >= 5]
            result.append((path, rows))
        except Exception as e:
            print(f"  Skip {f}: {e}")
    return result


def card_matches(row, keywords):
    """True if any keyword appears in front (col 0) or English (col 1). Case-insensitive."""
    if not row or len(row) < 2:
        return False
    text = (row[0] + " " + row[1]).lower()
    return any(kw.lower() in text for kw in keywords)


def build_redemittel_deck(phrases, tag):
    """Build deck with only Redemittel (phrases)."""
    out_rows = []
    for german, english in phrases:
        front = german.strip()
        out_rows.append([front, english, back(german, english), tag, LEVEL_TAG])
    return out_rows


def build_vocab_deck(keywords, all_theme_rows, tag):
    """Build deck with only cards from theme decks that match keywords. No Redemittel."""
    out_rows = []
    seen = set()
    for _path, rows in all_theme_rows:
        for row in rows:
            if len(row) < 5:
                continue
            front = (row[0] or "").strip()
            if not front or front in seen:
                continue
            if not card_matches(row, keywords):
                continue
            seen.add(front)
            row_copy = list(row)
            row_copy[3] = tag
            row_copy[4] = LEVEL_TAG
            out_rows.append(row_copy)
    return out_rows


def write_tsv(filename, tag, rows):
    path = os.path.join(OUTPUT_DIR, filename)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        for row in rows:
            writer.writerow(row)
    return path, len(rows)


def main():
    all_theme_rows = read_theme_tsvs()
    print(f"Loaded {len(all_theme_rows)} theme decks for matching.")

    # 6 decks: Redemittel only + Vocab only for each of Teil 2, Teil 3, Beschwerde
    r2 = build_redemittel_deck(SPEAKING_TEIL2, "B2_Speaking_Teil2_Redemittel")
    v2 = build_vocab_deck(TEIL2_KEYWORDS, all_theme_rows, "B2_Speaking_Teil2_Vocab")
    r3 = build_redemittel_deck(SPEAKING_TEIL3, "B2_Speaking_Teil3_Redemittel")
    v3 = build_vocab_deck(TEIL3_KEYWORDS, all_theme_rows, "B2_Speaking_Teil3_Vocab")
    rb = build_redemittel_deck(WRITING_BESCHWERDE, "B2_Writing_Beschwerde_Redemittel")
    vb = build_vocab_deck(BESCHWERDE_KEYWORDS, all_theme_rows, "B2_Writing_Beschwerde_Vocab")

    out_r2, n_r2 = write_tsv("speaking_teil2_redemittel.tsv", "B2_Speaking_Teil2_Redemittel", r2)
    out_v2, n_v2 = write_tsv("speaking_teil2_vocab.tsv", "B2_Speaking_Teil2_Vocab", v2)
    out_r3, n_r3 = write_tsv("speaking_teil3_redemittel.tsv", "B2_Speaking_Teil3_Redemittel", r3)
    out_v3, n_v3 = write_tsv("speaking_teil3_vocab.tsv", "B2_Speaking_Teil3_Vocab", v3)
    out_rb, n_rb = write_tsv("writing_beschwerde_redemittel.tsv", "B2_Writing_Beschwerde_Redemittel", rb)
    out_vb, n_vb = write_tsv("writing_beschwerde_vocab.tsv", "B2_Writing_Beschwerde_Vocab", vb)

    print("B2 Telc – 6 decks written (Redemittel + Vocab separate):")
    print(f"  1. Speaking Teil 2 Redemittel: {n_r2} cards → {out_r2}")
    print(f"  2. Speaking Teil 2 Vocab:      {n_v2} cards → {out_v2}")
    print(f"  3. Speaking Teil 3 Redemittel: {n_r3} cards → {out_r3}")
    print(f"  4. Speaking Teil 3 Vocab:      {n_v3} cards → {out_v3}")
    print(f"  5. Writing Beschwerde Redemittel: {n_rb} cards → {out_rb}")
    print(f"  6. Writing Beschwerde Vocab:   {n_vb} cards → {out_vb}")


if __name__ == "__main__":
    main()
