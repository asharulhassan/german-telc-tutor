#!/usr/bin/env python3
"""
Build theme_25_Exam_Ready.tsv (Exam deck):
- All theme_22, theme_23, extra Redemittel, and ALL theme_24 (New Words).
- Then important vocab from theme_01–21 (nouns, verbs, adjectives, adverbs only),
  by theme priority, until ~500 total (soft cap; may exceed slightly from verb splits).
- For VERBS with "Alternative meanings with prepositions": replace 1 card with multiple
  (one per prep, plus one per no-prep use when present).
"""
import csv
import os
import re

OUTPUT_DIR = "anki_output"
EXAM_READY_TAG = "Theme_25_Exam Ready"
LEVEL_TAG = "A1-B1"
CRAM_TARGET = 600  # soft barrier (22+23+extra+all24 ≈571, then fill to ~600 with theme_01–21 vocab)

# Theme priority for picking "important" exam vocab from theme_01–21 (higher = more exam-relevant)
THEME_PRIORITY = {
    6: 10, 7: 10, 8: 10, 14: 9, 19: 9, 21: 9, 3: 8, 5: 8, 9: 7, 11: 7, 15: 7,
    4: 6, 10: 6, 16: 6, 17: 5, 18: 5, 12: 4, 13: 4, 1: 3, 2: 3, 20: 3,
}


def is_vocab_card(front):
    """True if card is Noun, Verb, Adjective, or Adverb (for pulling from theme_01–21)."""
    if not front or not isinstance(front, str):
        return False
    return "[Noun]" in front or "[Verb]" in front or "[Adjective]" in front or "[Adverb]" in front

# Extra Redemittel for B2 writing (email request/complaint) and speaking (debate, planning)
EXTRA_REDEMITTEL = [
    ("Sehr geehrte Damen und Herren [Phrase]", "Dear Sir or Madam", "<b>ENGLISH TRANSLATION:</b> Dear Sir or Madam<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Sehr geehrte Damen und Herren, ich schreibe Ihnen wegen ...<br> <i>Dear Sir or Madam, I am writing to you regarding ...</i><br><br>"),
    ("Sehr geehrte Frau ... / Sehr geehrter Herr ... [Phrase]", "Dear Ms ... / Dear Mr ...", "<b>ENGLISH TRANSLATION:</b> Dear Ms ... / Dear Mr ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Sehr geehrte Frau Müller, vielen Dank für Ihre Anfrage.<br> <i>Dear Ms Müller, thank you for your inquiry.</i><br><br>"),
    ("Mit Bezug auf Ihr Schreiben vom ... [Phrase]", "With reference to your letter of ...", "<b>ENGLISH TRANSLATION:</b> With reference to your letter of ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Mit Bezug auf Ihr Schreiben vom 5. März möchte ich folgendes mitteilen.<br> <i>With reference to your letter of 5 March I would like to inform you of the following.</i><br><br>"),
    ("Ich möchte Sie bitten, ... [Phrase]", "I would like to ask you to ...", "<b>ENGLISH TRANSLATION:</b> I would like to ask you to ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich möchte Sie bitten, mir weitere Informationen zu schicken.<br> <i>I would like to ask you to send me further information.</i><br><br>"),
    ("Ich fordere Sie auf, ... [Phrase]", "I call upon you to ... / I demand that you ...", "<b>ENGLISH TRANSLATION:</b> I call upon you to ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich fordere Sie auf, den Betrag bis zum 15. zu erstatten.<br> <i>I demand that you refund the amount by the 15th.</i><br><br>"),
    ("Ich erwarte eine Stellungnahme bis zum ... [Phrase]", "I expect a response by ...", "<b>ENGLISH TRANSLATION:</b> I expect a response by ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich erwarte eine Stellungnahme bis zum 20. April.<br> <i>I expect a response by 20 April.</i><br><br>"),
    ("Für weitere Informationen stehe ich Ihnen gerne zur Verfügung. [Phrase]", "I am happy to provide further information.", "<b>ENGLISH TRANSLATION:</b> I am happy to provide further information.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Für weitere Informationen stehe ich Ihnen gerne zur Verfügung.<br> <i>I am happy to provide further information.</i><br><br>"),
    ("Meiner Meinung nach / Meiner Ansicht nach [Phrase]", "In my opinion / In my view", "<b>ENGLISH TRANSLATION:</b> In my opinion / In my view<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Meiner Meinung nach ist das eine gute Lösung.<br> <i>In my opinion that is a good solution.</i><br><br>"),
    ("Ein weiteres Argument dafür ist ... [Phrase]", "A further argument in favour is ...", "<b>ENGLISH TRANSLATION:</b> A further argument in favour is ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ein weiteres Argument dafür ist der Umweltschutz.<br> <i>A further argument in favour is environmental protection.</i><br><br>"),
    ("Ein weiteres Argument dagegen ist ... [Phrase]", "A further argument against is ...", "<b>ENGLISH TRANSLATION:</b> A further argument against is ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ein weiteres Argument dagegen ist der hohe Preis.<br> <i>A further argument against is the high cost.</i><br><br>"),
    ("Das spricht dafür, dass ... [Phrase]", "That speaks in favour of the fact that ...", "<b>ENGLISH TRANSLATION:</b> That speaks in favour of ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Das spricht dafür, dass wir mehr Zeit brauchen.<br> <i>That speaks in favour of us needing more time.</i><br><br>"),
    ("Das spricht dagegen, dass ... [Phrase]", "That speaks against the fact that ...", "<b>ENGLISH TRANSLATION:</b> That speaks against ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Das spricht dagegen, dass wir sofort starten.<br> <i>That speaks against us starting immediately.</i><br><br>"),
    ("Abschließend lässt sich sagen, dass ... [Phrase]", "In conclusion it can be said that ...", "<b>ENGLISH TRANSLATION:</b> In conclusion it can be said that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Abschließend lässt sich sagen, dass die Vorteile überwiegen.<br> <i>In conclusion it can be said that the advantages outweigh.</i><br><br>"),
    ("Wie wär es mit ...? [Phrase]", "How about ...?", "<b>ENGLISH TRANSLATION:</b> How about ...?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Wie wär es mit einem Treffen am Freitag?<br> <i>How about a meeting on Friday?</i><br><br>"),
    ("Wären Sie einverstanden, wenn ...? [Phrase]", "Would you agree if ...?", "<b>ENGLISH TRANSLATION:</b> Would you agree if ...?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Wären Sie einverstanden, wenn wir den Termin verschieben?<br> <i>Would you agree if we postponed the appointment?</i><br><br>"),
    ("Könnten wir uns auf ... einigen? [Phrase]", "Could we agree on ...?", "<b>ENGLISH TRANSLATION:</b> Could we agree on ...?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Könnten wir uns auf nächste Woche einigen?<br> <i>Could we agree on next week?</i><br><br>"),
    ("Ich schlage vor, dass wir ... [Phrase]", "I suggest that we ...", "<b>ENGLISH TRANSLATION:</b> I suggest that we ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich schlage vor, dass wir zuerst die Agenda besprechen.<br> <i>I suggest that we first discuss the agenda.</i><br><br>"),
    ("Ich bin der Meinung, dass ... [Phrase]", "I am of the opinion that ...", "<b>ENGLISH TRANSLATION:</b> I am of the opinion that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich bin der Meinung, dass wir mehr Zeit einplanen sollten.<br> <i>I am of the opinion that we should plan more time.</i><br><br>"),
    ("Ein wichtiger Punkt ist ... [Phrase]", "An important point is ...", "<b>ENGLISH TRANSLATION:</b> An important point is ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ein wichtiger Punkt ist die Finanzierung.<br> <i>An important point is the funding.</i><br><br>"),
    ("Zunächst möchte ich ... [Phrase]", "First I would like to ...", "<b>ENGLISH TRANSLATION:</b> First I would like to ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Zunächst möchte ich mich für die Einladung bedanken.<br> <i>First I would like to thank you for the invitation.</i><br><br>"),
    ("Im Folgenden werde ich ... [Phrase]", "In the following I will ...", "<b>ENGLISH TRANSLATION:</b> In the following I will ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Im Folgenden werde ich die Vor- und Nachteile nennen.<br> <i>In the following I will list the advantages and disadvantages.</i><br><br>"),
    ("Zum Schluss / Abschließend ... [Phrase]", "Finally / In conclusion ...", "<b>ENGLISH TRANSLATION:</b> Finally / In conclusion ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Abschließend möchte ich betonen, wie wichtig das ist.<br> <i>In conclusion I would like to emphasize how important this is.</i><br><br>"),
    ("Ich freue mich auf Ihre Antwort. [Phrase]", "I look forward to your reply.", "<b>ENGLISH TRANSLATION:</b> I look forward to your reply.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich freue mich auf Ihre Antwort.<br> <i>I look forward to your reply.</i><br><br>"),
    ("Über eine baldige Rückmeldung würde ich mich freuen. [Phrase]", "I would appreciate a prompt reply.", "<b>ENGLISH TRANSLATION:</b> I would appreciate a prompt reply.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Über eine baldige Rückmeldung würde ich mich freuen.<br> <i>I would appreciate a prompt reply.</i><br><br>"),
    # Speaking Teil 2 (Text zusammenfassen / Meinung / Erfahrungen)
    ("Die Überschrift des Textes ist „…“ [Phrase]", "The heading of the text is '...'", "<b>ENGLISH TRANSLATION:</b> The heading of the text is '...'<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Die Überschrift des Textes ist „…“.<br> <i>The heading of the text is '...'.</i><br><br>"),
    ("Der Titel des Textes lautet „…“ [Phrase]", "The title of the text is '...'", "<b>ENGLISH TRANSLATION:</b> The title of the text is '...'<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Der Titel des Textes lautet „…“.<br> <i>The title of the text is '...'.</i><br><br>"),
    ("Der Text handelt von … [Phrase]", "The text is about ...", "<b>ENGLISH TRANSLATION:</b> The text is about ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Der Text handelt von …<br> <i>The text is about ...</i><br><br>"),
    ("Der Text handelt von der Frage, ob … [Phrase]", "The text deals with the question whether ...", "<b>ENGLISH TRANSLATION:</b> The text deals with the question whether ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Der Text handelt von der Frage, ob es gut oder schlecht ist, wenn …<br> <i>The text deals with the question whether it is good or bad if ...</i><br><br>"),
    ("Der Text handelt davon, dass … [Phrase]", "The text is about the fact that ...", "<b>ENGLISH TRANSLATION:</b> The text is about the fact that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Der Text handelt davon, dass …<br> <i>The text is about the fact that ...</i><br><br>"),
    ("In dem Text geht es um die Frage, ob … [Phrase]", "In the text it is about the question whether ...", "<b>ENGLISH TRANSLATION:</b> In the text it is about the question whether ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> In dem Text geht es um die Frage, ob …<br> <i>In the text it is about the question whether ...</i><br><br>"),
    ("In dem Text geht es um das Thema … [Phrase]", "In the text it is about the topic ...", "<b>ENGLISH TRANSLATION:</b> In the text it is about the topic ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> In dem Text geht es um das Thema …<br> <i>In the text it is about the topic ...</i><br><br>"),
    ("Im Text steht, dass … [Phrase]", "In the text it says that ...", "<b>ENGLISH TRANSLATION:</b> In the text it says that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Im Text steht, dass …<br> <i>In the text it says that ...</i><br><br>"),
    ("Der Autor sagt / schreibt, dass … [Phrase]", "The author says / writes that ...", "<b>ENGLISH TRANSLATION:</b> The author says / writes that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Der Autor sagt / schreibt, dass …<br> <i>The author says / writes that ...</i><br><br>"),

    ("Was denkst / meinst / findest du? [Phrase]", "What do you think / mean / find?", "<b>ENGLISH TRANSLATION:</b> What do you think?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was denkst / meinst / findest du?<br> <i>What do you think?</i><br><br>"),
    ("Was ist deine Meinung zu dem Thema? [Phrase]", "What is your opinion on the topic?", "<b>ENGLISH TRANSLATION:</b> What is your opinion on the topic?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was ist deine Meinung zu dem Thema?<br> <i>What is your opinion on the topic?</i><br><br>"),
    ("Wie siehst du das? [Phrase]", "How do you see that?", "<b>ENGLISH TRANSLATION:</b> How do you see that?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Wie siehst du das?<br> <i>How do you see that?</i><br><br>"),
    ("Was sagst du dazu? [Phrase]", "What do you say about that?", "<b>ENGLISH TRANSLATION:</b> What do you say about that?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was sagst du dazu?<br> <i>What do you say about that?</i><br><br>"),
    ("Siehst du das auch so? [Phrase]", "Do you see it the same way?", "<b>ENGLISH TRANSLATION:</b> Do you see it the same way?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Siehst du das auch so?<br> <i>Do you see it the same way?</i><br><br>"),
    ("Siehst du das anders? [Phrase]", "Do you see it differently?", "<b>ENGLISH TRANSLATION:</b> Do you see it differently?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Siehst du das anders?<br> <i>Do you see it differently?</i><br><br>"),
    ("Stimmst du mir zu? [Phrase]", "Do you agree with me?", "<b>ENGLISH TRANSLATION:</b> Do you agree with me?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Stimmst du mir zu?<br> <i>Do you agree with me?</i><br><br>"),
    ("Würdest du mir zustimmen? [Phrase]", "Would you agree with me?", "<b>ENGLISH TRANSLATION:</b> Would you agree with me?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Würdest du mir zustimmen?<br> <i>Would you agree with me?</i><br><br>"),
    ("Was denkst du darüber? [Phrase]", "What do you think about it?", "<b>ENGLISH TRANSLATION:</b> What do you think about it?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was denkst du darüber?<br> <i>What do you think about it?</i><br><br>"),

    ("Ich finde / denke / glaube / meine, dass … [Phrase]", "I think / believe that ...", "<b>ENGLISH TRANSLATION:</b> I think / believe that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich finde / denke / glaube / meine, dass …<br> <i>I think / believe that ...</i><br><br>"),
    ("Meiner Meinung nach ist es … [Phrase]", "In my opinion it is ...", "<b>ENGLISH TRANSLATION:</b> In my opinion it is ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Meiner Meinung nach ist es wichtig, dass …<br> <i>In my opinion it is important that ...</i><br><br>"),
    ("Meiner Ansicht nach ist es gut, wenn … [Phrase]", "In my view it is good if ...", "<b>ENGLISH TRANSLATION:</b> In my view it is good if ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Meiner Ansicht nach ist es gut, wenn …<br> <i>In my view it is good if ...</i><br><br>"),
    ("Meiner Meinung nach sollte man … [Phrase]", "In my opinion one should ...", "<b>ENGLISH TRANSLATION:</b> In my opinion one should ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Meiner Meinung nach sollte man mehr Sport treiben.<br> <i>In my opinion one should do more sport.</i><br><br>"),
    ("Ich bin der Meinung, dass … [Phrase]", "I am of the opinion that ...", "<b>ENGLISH TRANSLATION:</b> I am of the opinion that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich bin der Meinung, dass …<br> <i>I am of the opinion that ...</i><br><br>"),
    ("Für mich ist es richtig / falsch, dass … [Phrase]", "For me it is right / wrong that ...", "<b>ENGLISH TRANSLATION:</b> For me it is right / wrong that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Für mich ist es falsch, dass …<br> <i>For me it is wrong that ...</i><br><br>"),
    ("Auf der einen Seite … auf der anderen Seite … [Phrase]", "On the one hand ... on the other hand ...", "<b>ENGLISH TRANSLATION:</b> On the one hand ... on the other hand ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Auf der einen Seite ist es praktisch, auf der anderen Seite ist es teuer.<br> <i>On the one hand it's practical, on the other hand it's expensive.</i><br><br>"),
    ("Einerseits …, andererseits … [Phrase]", "On the one hand ..., on the other hand ...", "<b>ENGLISH TRANSLATION:</b> On the one hand ..., on the other hand ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Einerseits spart man Zeit, andererseits verliert man Kontakt.<br> <i>On the one hand you save time, on the other hand you lose contact.</i><br><br>"),
    ("Mich stört es, wenn … [Phrase]", "It bothers me when ...", "<b>ENGLISH TRANSLATION:</b> It bothers me when ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Mich stört es, wenn …<br> <i>It bothers me when ...</i><br><br>"),
    ("Ein Vorteil / Nachteil ist, dass … [Phrase]", "An advantage / disadvantage is that ...", "<b>ENGLISH TRANSLATION:</b> An advantage / disadvantage is that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ein Vorteil ist, dass … / Ein Nachteil ist, dass …<br> <i>An advantage is that ... / A disadvantage is that ...</i><br><br>"),
    ("Zwar ist es richtig, dass …, aber … [Phrase]", "It's true that ..., but ...", "<b>ENGLISH TRANSLATION:</b> It's true that ..., but ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Zwar ist es richtig, dass …, aber …<br> <i>It's true that ..., but ...</i><br><br>"),
    ("Ich bin davon überzeugt, dass … [Phrase]", "I am convinced that ...", "<b>ENGLISH TRANSLATION:</b> I am convinced that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich bin davon überzeugt, dass …<br> <i>I am convinced that ...</i><br><br>"),
    ("Ich kann mir vorstellen, dass … in Zukunft … [Phrase]", "I can imagine that ... in the future ...", "<b>ENGLISH TRANSLATION:</b> I can imagine that ... in the future ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich kann mir vorstellen, dass … in Zukunft …<br> <i>I can imagine that ... in the future ...</i><br><br>"),
    ("Ich würde mir wünschen, dass … [Phrase]", "I would wish that ...", "<b>ENGLISH TRANSLATION:</b> I would wish that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich würde mir wünschen, dass …<br> <i>I would wish that ...</i><br><br>"),
    ("Ich verstehe nicht, warum … [Phrase]", "I don't understand why ...", "<b>ENGLISH TRANSLATION:</b> I don't understand why ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich verstehe nicht, warum …<br> <i>I don't understand why ...</i><br><br>"),
    ("Ich finde es schade, dass … [Phrase]", "I find it a pity that ...", "<b>ENGLISH TRANSLATION:</b> I find it a pity that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich finde es schade, dass …<br> <i>I find it a pity that ...</i><br><br>"),

    ("Hast du Erfahrungen mit dem Thema? [Phrase]", "Do you have experience with the topic?", "<b>ENGLISH TRANSLATION:</b> Do you have experience with the topic?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Hast du Erfahrungen mit dem Thema?<br> <i>Do you have experience with the topic?</i><br><br>"),
    ("Wie ist das in deinem Heimatland? [Phrase]", "How is that in your home country?", "<b>ENGLISH TRANSLATION:</b> How is that in your home country?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Wie ist das in deinem Heimatland?<br> <i>How is that in your home country?</i><br><br>"),
    ("In meinem Heimatland ist es ähnlich wie in Deutschland. [Phrase]", "In my home country it's similar to Germany.", "<b>ENGLISH TRANSLATION:</b> In my home country it's similar to Germany.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> In meinem Heimatland ist es ähnlich wie in Deutschland.<br> <i>In my home country it's similar to Germany.</i><br><br>"),
    ("In meinem Heimatland ist es anders als in Deutschland. Bei uns … [Phrase]", "In my home country it's different than in Germany. For us ...", "<b>ENGLISH TRANSLATION:</b> In my home country it's different than in Germany. For us ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> In meinem Heimatland ist es anders als in Deutschland. Bei uns …<br> <i>In my home country it's different than in Germany. For us ...</i><br><br>"),
    ("Ich habe die Erfahrung gemacht, dass … [Phrase]", "I have experienced that ...", "<b>ENGLISH TRANSLATION:</b> I have experienced that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich habe die Erfahrung gemacht, dass …<br> <i>I have experienced that ...</i><br><br>"),
    ("Aus Erfahrung kann ich sagen, dass … [Phrase]", "From experience I can say that ...", "<b>ENGLISH TRANSLATION:</b> From experience I can say that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Aus Erfahrung kann ich sagen, dass …<br> <i>From experience I can say that ...</i><br><br>"),
    ("Ich habe einmal erlebt, dass … [Phrase]", "I once experienced that ...", "<b>ENGLISH TRANSLATION:</b> I once experienced that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich habe einmal erlebt, dass …<br> <i>I once experienced that ...</i><br><br>"),
    ("Ich persönlich habe mit dem Thema noch keine Erfahrungen, aber … [Phrase]", "Personally I don't have experience with the topic yet, but ...", "<b>ENGLISH TRANSLATION:</b> Personally I don't have experience with the topic yet, but ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich persönlich habe mit dem Thema noch keine Erfahrungen, aber …<br> <i>Personally I don't have experience with the topic yet, but ...</i><br><br>"),
    ("In meiner Kindheit habe ich … [Phrase]", "In my childhood I ...", "<b>ENGLISH TRANSLATION:</b> In my childhood I ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> In meiner Kindheit habe ich …<br> <i>In my childhood I ...</i><br><br>"),
    ("In meiner Familie … [Phrase]", "In my family ...", "<b>ENGLISH TRANSLATION:</b> In my family ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> In meiner Familie …<br> <i>In my family ...</i><br><br>"),
    ("Ich habe gehört / gelesen, dass … [Phrase]", "I heard / read that ...", "<b>ENGLISH TRANSLATION:</b> I heard / read that ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich habe gehört / gelesen, dass …<br> <i>I heard / read that ...</i><br><br>"),

    # Speaking Teil 3 (Planen: vorschlagen / zustimmen / widersprechen / Abschluss)
    ("Wie du weißt, sollen wir zusammen … planen. [Phrase]", "As you know, we should plan ... together.", "<b>ENGLISH TRANSLATION:</b> As you know, we should plan ... together.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Wie du weißt, sollen wir zusammen … planen.<br> <i>As you know, we should plan ... together.</i><br><br>"),
    ("Unsere Aufgabe ist es, … zu planen. [Phrase]", "Our task is to plan ...", "<b>ENGLISH TRANSLATION:</b> Our task is to plan ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Unsere Aufgabe ist es, … zu planen.<br> <i>Our task is to plan ...</i><br><br>"),
    ("Wir sollen gemeinsam … organisieren. [Phrase]", "We should organize ... together.", "<b>ENGLISH TRANSLATION:</b> We should organize ... together.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Wir sollen gemeinsam … organisieren.<br> <i>We should organize ... together.</i><br><br>"),

    ("Mein Vorschlag ist, dass wir … [Phrase]", "My suggestion is that we ...", "<b>ENGLISH TRANSLATION:</b> My suggestion is that we ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Mein Vorschlag ist, dass wir …<br> <i>My suggestion is that we ...</i><br><br>"),
    ("Es wäre gut, wenn wir … [Phrase]", "It would be good if we ...", "<b>ENGLISH TRANSLATION:</b> It would be good if we ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Es wäre gut, wenn wir …<br> <i>It would be good if we ...</i><br><br>"),
    ("Meine Idee wäre, dass wir … [Phrase]", "My idea would be that we ...", "<b>ENGLISH TRANSLATION:</b> My idea would be that we ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Meine Idee wäre, dass wir …<br> <i>My idea would be that we ...</i><br><br>"),
    ("Ich hätte da eine Idee. Wir könnten … [Phrase]", "I have an idea. We could ...", "<b>ENGLISH TRANSLATION:</b> I have an idea. We could ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich hätte da eine Idee. Wir könnten …<br> <i>I have an idea. We could ...</i><br><br>"),
    ("Ich würde gut finden, wenn wir … [Phrase]", "I would like it if we ...", "<b>ENGLISH TRANSLATION:</b> I would like it if we ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich würde gut finden, wenn wir …<br> <i>I would like it if we ...</i><br><br>"),

    ("Was hältst du davon? [Phrase]", "What do you think about it?", "<b>ENGLISH TRANSLATION:</b> What do you think about it?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was hältst du davon?<br> <i>What do you think about it?</i><br><br>"),
    ("Was ist deine Meinung? [Phrase]", "What is your opinion?", "<b>ENGLISH TRANSLATION:</b> What is your opinion?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was ist deine Meinung?<br> <i>What is your opinion?</i><br><br>"),
    ("Was schlägst du vor? [Phrase]", "What do you suggest?", "<b>ENGLISH TRANSLATION:</b> What do you suggest?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was schlägst du vor?<br> <i>What do you suggest?</i><br><br>"),
    ("Hast du einen (anderen) Vorschlag? [Phrase]", "Do you have another suggestion?", "<b>ENGLISH TRANSLATION:</b> Do you have another suggestion?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Hast du einen (anderen) Vorschlag?<br> <i>Do you have another suggestion?</i><br><br>"),
    ("Hast du eine (bessere) Idee? [Phrase]", "Do you have a better idea?", "<b>ENGLISH TRANSLATION:</b> Do you have a better idea?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Hast du eine (bessere) Idee?<br> <i>Do you have a better idea?</i><br><br>"),
    ("Bist du einverstanden damit, wenn wir …? [Phrase]", "Would you agree if we ...?", "<b>ENGLISH TRANSLATION:</b> Would you agree if we ...?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Bist du einverstanden damit, wenn wir …?<br> <i>Would you agree if we ...?</i><br><br>"),
    ("Was hältst du davon, wenn wir …? [Phrase]", "How about if we ...?", "<b>ENGLISH TRANSLATION:</b> How about if we ...?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was hältst du davon, wenn wir …?<br> <i>How about if we ...?</i><br><br>"),
    ("Was brauchen wir noch? [Phrase]", "What else do we need?", "<b>ENGLISH TRANSLATION:</b> What else do we need?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was brauchen wir noch?<br> <i>What else do we need?</i><br><br>"),
    ("Was ist noch wichtig? [Phrase]", "What else is important?", "<b>ENGLISH TRANSLATION:</b> What else is important?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was ist noch wichtig?<br> <i>What else is important?</i><br><br>"),
    ("Was müssen wir noch planen? [Phrase]", "What else do we have to plan?", "<b>ENGLISH TRANSLATION:</b> What else do we have to plan?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was müssen wir noch planen?<br> <i>What else do we have to plan?</i><br><br>"),
    ("Was müssen wir noch beachten? [Phrase]", "What else do we need to pay attention to?", "<b>ENGLISH TRANSLATION:</b> What else do we need to pay attention to?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Was müssen wir noch beachten?<br> <i>What else do we need to pay attention to?</i><br><br>"),

    ("Das ist eine gute Idee. [Phrase]", "That's a good idea.", "<b>ENGLISH TRANSLATION:</b> That's a good idea.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Das ist eine gute Idee.<br> <i>That's a good idea.</i><br><br>"),
    ("Das ist ein guter Vorschlag / Plan. [Phrase]", "That's a good suggestion / plan.", "<b>ENGLISH TRANSLATION:</b> That's a good suggestion / plan.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Das ist ein guter Vorschlag / Plan.<br> <i>That's a good suggestion / plan.</i><br><br>"),
    ("Ich bin (ganz) deiner Meinung. [Phrase]", "I totally agree with you.", "<b>ENGLISH TRANSLATION:</b> I totally agree with you.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich bin (ganz) deiner Meinung.<br> <i>I totally agree with you.</i><br><br>"),
    ("Ich bin der gleichen Meinung wie du. [Phrase]", "I have the same opinion as you.", "<b>ENGLISH TRANSLATION:</b> I have the same opinion as you.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich bin der gleichen Meinung wie du.<br> <i>I have the same opinion as you.</i><br><br>"),
    ("Ich stimme dir zu. [Phrase]", "I agree with you.", "<b>ENGLISH TRANSLATION:</b> I agree with you.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich stimme dir zu.<br> <i>I agree with you.</i><br><br>"),
    ("Du hast Recht. [Phrase]", "You're right.", "<b>ENGLISH TRANSLATION:</b> You're right.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Du hast Recht.<br> <i>You're right.</i><br><br>"),
    ("Das sehe ich auch so. [Phrase]", "I see it the same way.", "<b>ENGLISH TRANSLATION:</b> I see it the same way.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Das sehe ich auch so.<br> <i>I see it the same way.</i><br><br>"),
    ("Das können wir so machen. [Phrase]", "We can do it like that.", "<b>ENGLISH TRANSLATION:</b> We can do it like that.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Das können wir so machen.<br> <i>We can do it like that.</i><br><br>"),

    ("Nein, ich halte das für keine gute Idee. [Phrase]", "No, I don't think that's a good idea.", "<b>ENGLISH TRANSLATION:</b> No, I don't think that's a good idea.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Nein, ich halte das für keine gute Idee.<br> <i>No, I don't think that's a good idea.</i><br><br>"),
    ("Ich bin nicht deiner Meinung. [Phrase]", "I don't agree with you.", "<b>ENGLISH TRANSLATION:</b> I don't agree with you.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich bin nicht deiner Meinung.<br> <i>I don't agree with you.</i><br><br>"),
    ("Ich sehe das anders als du. [Phrase]", "I see it differently than you.", "<b>ENGLISH TRANSLATION:</b> I see it differently than you.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich sehe das anders als du.<br> <i>I see it differently than you.</i><br><br>"),
    ("Da muss ich dir widersprechen. [Phrase]", "I have to disagree with you there.", "<b>ENGLISH TRANSLATION:</b> I have to disagree with you there.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Da muss ich dir widersprechen.<br> <i>I have to disagree with you there.</i><br><br>"),
    ("Ich habe einen besseren Vorschlag. [Phrase]", "I have a better suggestion.", "<b>ENGLISH TRANSLATION:</b> I have a better suggestion.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich habe einen besseren Vorschlag.<br> <i>I have a better suggestion.</i><br><br>"),
    ("Ich habe eine bessere Idee. [Phrase]", "I have a better idea.", "<b>ENGLISH TRANSLATION:</b> I have a better idea.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich habe eine bessere Idee.<br> <i>I have a better idea.</i><br><br>"),
    ("Ich glaube nicht, dass das funktioniert. [Phrase]", "I don't think that works.", "<b>ENGLISH TRANSLATION:</b> I don't think that works.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich glaube nicht, dass das funktioniert.<br> <i>I don't think that works.</i><br><br>"),
    ("Es wäre (vielleicht) besser, wenn wir … [Phrase]", "It would (maybe) be better if we ...", "<b>ENGLISH TRANSLATION:</b> It would (maybe) be better if we ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Es wäre (vielleicht) besser, wenn wir …<br> <i>It would (maybe) be better if we ...</i><br><br>"),
    ("Denkst du nicht, dass es besser wäre, wenn wir …? [Phrase]", "Don't you think it would be better if we ...?", "<b>ENGLISH TRANSLATION:</b> Don't you think it would be better if we ...?<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Denkst du nicht, dass es besser wäre, wenn wir …?<br> <i>Don't you think it would be better if we ...?</i><br><br>"),
    ("Ich bezweifle, dass das funktioniert. [Phrase]", "I doubt that works.", "<b>ENGLISH TRANSLATION:</b> I doubt that works.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich bezweifle, dass das funktioniert.<br> <i>I doubt that works.</i><br><br>"),

    ("Ich fasse noch einmal zusammen, was wir geplant haben: … [Phrase]", "Let me summarize again what we have planned: ...", "<b>ENGLISH TRANSLATION:</b> Let me summarize again what we have planned: ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Ich fasse noch einmal zusammen, was wir geplant haben: …<br> <i>Let me summarize again what we have planned: ...</i><br><br>"),
    ("Unser Plan ist also … [Phrase]", "So our plan is ...", "<b>ENGLISH TRANSLATION:</b> So our plan is ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Unser Plan ist also …<br> <i>So our plan is ...</i><br><br>"),
    ("Wir machen also Folgendes: … [Phrase]", "So we will do the following: ...", "<b>ENGLISH TRANSLATION:</b> So we will do the following: ...<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Wir machen also Folgendes: …<br> <i>So we will do the following: ...</i><br><br>"),
    ("Wir können uns am Wochenende treffen und alles noch einmal genauer besprechen. [Phrase]", "We can meet on the weekend and discuss everything again in more detail.", "<b>ENGLISH TRANSLATION:</b> We can meet on the weekend and discuss everything again in more detail.<br><br> <b>EXAM-FOCUSED SENTENCE:</b><br> Wir können uns am Wochenende treffen und alles noch einmal genauer besprechen.<br> <i>We can meet on the weekend and discuss everything again in more detail.</i><br><br>"),
]


def read_tsv_rows(path):
    """Read a theme TSV; return list of rows (each row = list of 5 fields)."""
    rows = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t", quotechar='"')
        for row in reader:
            if len(row) >= 5:
                rows.append(row)
            elif len(row) == 1 and "\t" in row[0]:
                parts = row[0].split("\t", 4)
                if len(parts) >= 5:
                    rows.append(parts)
    return rows


# Match " + prep (Case):</b> meaning<br> German<br> <i>English</i>" (with preposition).
_ALT_PREP_RE = re.compile(
    r" \+ (\w+) \((\w+)\):</b>([^<]*)<br>\s*([^<]+)<br>\s*<i>([^<]+)</i>",
    re.IGNORECASE,
)
# Match " + (Case):</b> meaning<br> German<br> <i>English</i>" (no preposition).
_ALT_NOPREP_RE = re.compile(
    r" \+ \((\w+)\):</b>([^<]*)<br>\s*([^<]+)<br>\s*<i>([^<]+)</i>",
    re.IGNORECASE,
)


def parse_alternative_meanings(html_back):
    """Extract (prep, case, meaning, ger_sent, eng_sent) for each block. prep is None for no-preposition use."""
    if "ALTERNATIVE MEANINGS WITH PREPOSITIONS" not in html_back:
        return []
    out = []
    for m in _ALT_PREP_RE.finditer(html_back):
        prep, case, meaning, ger, eng = m.groups()
        if prep and prep.strip():
            out.append((prep.strip(), case.strip(), meaning.strip(), ger.strip(), eng.strip()))
    for m in _ALT_NOPREP_RE.finditer(html_back):
        case, meaning, ger, eng = m.groups()
        out.append((None, case.strip(), meaning.strip(), ger.strip(), eng.strip()))
    return out


def extract_conjugation_perfekt(html_back):
    """Get the Conjugation table + Perfekt section (and optional EXAM-FOCUSED) from original back, with ALTERNATIVE MEANINGS section removed."""
    if "<b>Conjugation:</b>" not in html_back:
        return ""
    start = html_back.find("<b>Conjugation:</b>")
    return html_back[start:].strip()


def build_verb_prep_back(meaning, prep, case, ger_sent, eng_sent, conjugation_tail):
    """One card back: meaning, case (with prep if present), example, then conjugation/perfekt."""
    case_part = f"+ {prep} ({case})" if prep else f"+ {case}"
    return (
        f"<b>ENGLISH TRANSLATION:</b> {meaning}<br><br> "
        f"<b>CASE REQUIREMENT:</b> {case_part}<br><br> "
        f"<b>EXAM-FOCUSED SENTENCE:</b><br> {ger_sent}<br> <i>{eng_sent}</i><br><br> "
        f"{conjugation_tail}"
    )


def process_row_for_exam(row, seen_fronts, out_rows):
    """
    Process one row for Exam Ready deck. If it's a [Verb] with alternative meanings,
    emit one card per verb+prep (front = verb + prep, back = that meaning only; reflexive: sich on front if original has sich).
    Otherwise add the row as-is. Returns number of cards added.
    """
    front = (row[0] or "").strip()
    if not front or front in seen_fronts:
        return 0
    english = (row[1] or "").strip()
    html_back = row[2] if len(row) > 2 else ""

    if "[Verb]" not in front or "ALTERNATIVE MEANINGS WITH PREPOSITIONS" not in html_back:
        seen_fronts.add(front)
        row_copy = list(row)
        if len(row_copy) >= 4:
            row_copy[3] = EXAM_READY_TAG
        if len(row_copy) >= 5:
            row_copy[4] = LEVEL_TAG
        out_rows.append(row_copy)
        return 1

    blocks = parse_alternative_meanings(html_back)
    if not blocks:
        seen_fronts.add(front)
        row_copy = list(row)
        if len(row_copy) >= 4:
            row_copy[3] = EXAM_READY_TAG
        if len(row_copy) >= 5:
            row_copy[4] = LEVEL_TAG
        out_rows.append(row_copy)
        return 1

    # Verb split: base = front without " [Verb]", keep "sich " if present (reflexive)
    base = front.replace(" [Verb]", "").strip()
    conjugation_tail = extract_conjugation_perfekt(html_back)
    added = 0
    for prep, case, meaning, ger_sent, eng_sent in blocks:
        if prep:
            new_front = f"{base} + {prep} [Verb]"
        else:
            # No preposition: front = "verb [Verb] (+ Case)" so multiple no-prep uses stay unique
            new_front = f"{base} [Verb] (+ {case})"
        if new_front in seen_fronts:
            continue
        seen_fronts.add(new_front)
        new_back = build_verb_prep_back(meaning, prep, case, ger_sent, eng_sent, conjugation_tail)
        out_rows.append([new_front, meaning, new_back, EXAM_READY_TAG, LEVEL_TAG])
        added += 1
    return added


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    seen_fronts = set()
    out_rows = []

    def add_rows(path, label, cap_cards=None, cap_rows=None):
        """cap_cards: max cards to add from this source. cap_rows: max rows to process (splits can add more cards)."""
        if not os.path.exists(path):
            return 0
        rows = read_tsv_rows(path)
        added = 0
        rows_processed = 0
        for row in rows:
            if cap_rows is not None and rows_processed >= cap_rows:
                break
            if cap_cards is not None and added >= cap_cards:
                break
            n = process_row_for_exam(row, seen_fronts, out_rows)
            added += n
            rows_processed += 1
        print(f"  {label}: {added} cards")
        return added

    # 1) All Exam Connectors (theme_22)
    path_22 = os.path.join(OUTPUT_DIR, "theme_22_Exam_Connectors.tsv")
    add_rows(path_22, "theme_22_Exam_Connectors")

    # 1b) B2 Zweiteilige Konnektoren (grammar & structure cards)
    path_22z = os.path.join(OUTPUT_DIR, "theme_22_Zweiteilige_Konnektoren.tsv")
    if os.path.isfile(path_22z):
        add_rows(path_22z, "theme_22_Zweiteilige_Konnektoren")

    # 2) All Redemittel (theme_23)
    path_23 = os.path.join(OUTPUT_DIR, "theme_23_Redemittel.tsv")
    add_rows(path_23, "theme_23_Redemittel")

    # 3) All extra Redemittel
    extra_added = 0
    for front, english, html_back in EXTRA_REDEMITTEL:
        if front.strip() in seen_fronts:
            continue
        seen_fronts.add(front.strip())
        out_rows.append([front.strip(), english, html_back, EXAM_READY_TAG, LEVEL_TAG])
        extra_added += 1
    print(f"  extra Redemittel: {extra_added}")

    # 4) All New Words (theme_24)
    path_24 = os.path.join(OUTPUT_DIR, "theme_24_New_Words.tsv")
    add_rows(path_24, "theme_24_New_Words")

    # 5) Important vocab from theme_01–21 (nouns, verbs, adjectives, adverbs) until ~500 total (soft cap)
    n_before_vocab = len(out_rows)
    by_theme = {}
    for num in range(1, 22):
        prefix = f"theme_{num:02d}"
        candidates = [f for f in os.listdir(OUTPUT_DIR) if f.startswith(prefix) and f.endswith(".tsv")]
        if not candidates:
            continue
        path = os.path.join(OUTPUT_DIR, candidates[0])
        try:
            rows = read_tsv_rows(path)
            vocab = [r for r in rows if is_vocab_card((r[0] or "").strip())]
            prio = THEME_PRIORITY.get(num, 5)
            by_theme[num] = (prio, vocab)
        except Exception as e:
            print(f"  Skip {candidates[0]}: {e}")
    sorted_themes = sorted(by_theme.keys(), key=lambda t: (-by_theme[t][0], t))
    vocab_added = 0
    for num in sorted_themes:
        if CRAM_TARGET and len(out_rows) >= CRAM_TARGET:
            break
        _, rows = by_theme[num]
        for row in rows:
            if CRAM_TARGET and len(out_rows) >= CRAM_TARGET:
                break
            n = process_row_for_exam(row, seen_fronts, out_rows)
            if n:
                vocab_added += n
    print(f"  theme_01–21 important vocab: {vocab_added} cards (soft cap ~{CRAM_TARGET})")

    out_path = os.path.join(OUTPUT_DIR, "theme_25_Exam_Ready.tsv")
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        for row in out_rows:
            writer.writerow(row)

    print(f"\nTotal cards in Exam Ready deck: {len(out_rows)} (target ~{CRAM_TARGET}; soft barrier)")
    print(f"Written: {out_path}")


if __name__ == "__main__":
    main()
