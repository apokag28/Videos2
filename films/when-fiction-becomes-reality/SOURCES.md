# When Fiction Becomes Reality: sources and fact check

Every factual statement in the narration, an interview bite used as fact, or text on screen has a row here,
and the script cites it by ID (`[S3]`). A claim with no verified row does not go in the film.

Status: `to check` · `verified` · `needs 2nd source` · `disputed` (say so on screen or in the narration) · `cut`

## Source register

Court-authored opinion text is outside copyright (government edicts doctrine); exhibits, database layouts and
editorial headnotes are not. Files are in `research/` (fetched by `tools/fetch_assets.py`; `.txt` beside each). Page numbers are PDF pages.

| ID | Document | Court, date, number | Copy used | Status |
|---|---|---|---|---|
| D01 | State v. Adamcik | Idaho Supreme Court, 2012 Opinion No. 23, filed January 25, 2012 (substitute opinion), Docket 34639 | court PDF via cases.justia.com, 64 pp. | read |
| D02 | State v. Draper | Idaho Supreme Court, 2011 Opinion No. 98, filed September 13, 2011, Docket 34667 | court PDF via cases.justia.com, 37 pp. | read |
| D03 | Andrew Conley v. State | Court of Appeals of Indiana, February 23, 2021, No. 19A-PC-3085 | court PDF via cases.justia.com, 57 pp. | read |
| D04 | Andrew Conley v. State | Indiana Supreme Court, decided March 23, 2022, No. 21S-PC-256 | court PDF via cases.justia.com, 17 pp. | read |
| D05 | People v. Henning | California Court of Appeal, 3rd Dist., filed October 14, 2009, C060371, certified for publication | copy supplied by the producer 2026-12-06: `research/D05-people-v-henning-2009.pdf` (28 pp.) | verified |
| D06 | United States v. Monsalvatge | US Court of Appeals, 2nd Cir., decided March 8, 2017, Nos. 14-1113 etc. | court PDF via cases.justia.com, 54 pp. | read |
| D07 | Byers v. Edmondson | Louisiana Court of Appeal, 1st Cir., May 15, 1998, No. 97 CA 0831, 712 So. 2d 681 | text from Harvard Caselaw Access Project (static.case.law), OCR | read |
| D08 | Byers v. Edmondson | Louisiana Court of Appeal, 1st Cir., June 5, 2002, No. 2001 CA 1184, 826 So. 2d 551; writ denied, La. Supreme Court, October 4, 2002, No. 2002-C-1811 | text from Harvard Caselaw Access Project, OCR | read |
| R01 | APA Resolution on Violent Video Games, February 2020 revision to the 2015 resolution (approved by the APA Council of Representatives, February 2020; the PDF behind the March 3, 2020 announcement "APA reaffirms position on violent video games and violent behavior") | American Psychological Association, © 2020 APA, 3 pp. | PDF supplied by the user 2026-12-05, kept in `research/restricted/` (copyrighted: not committed). The press release itself was not read | read |
| W1 | Wikipedia summaries: *Scream (1996 film)*, *Dexter (TV series)*, *Grand Theft Auto: San Andreas* | en.wikipedia.org, accessed 2026-12-05 | release facts only | read |
| W2 | Wikipedia place coordinates: Pocatello, Idaho; Rising Sun, Indiana; Rocklin, California; Queens, New York; Ponchatoula, Louisiana | en.wikipedia.org REST summary API, accessed 2026-12-05 | map pins only (city centres, never a crime scene); in `build/places.json` | read |

For D07 and D08 the visual is the court's own text, typeset, never the West headnotes or the database layout.
The OCR misreads a few words (e.g. "Ponehatoula", "Natural Bom Killers"); quote from a corrected reading.

## Claims

| ID | Claim, as worded in the film | Source and where | Status |
|---|---|---|---|
| S1 | *Scream* (1996), Wes Craven | W1 | verified |
| S2 | Cassie Jo Stoddart was 16 and attended high school in Pocatello | D01 p. 42 (born December 21, 1989, murdered September 22, 2006, as quoted from the trial record); D01 p. 51 ("fellow high school student"); D02 p. 19 (Pocatello High School) | verified |
| S3 | She was murdered in September 2006 | D02 p. 1: "murdered during the night of September 22nd to 23rd, 2006" | verified |
| S4 | Brian Draper and Torey Adamcik, two teenagers from her school, were charged | D02 p. 1: both juveniles, "arrested and charged with murder and conspiracy to commit murder, tried as adults" | verified |
| S5 | The defendants' own recordings existed before the murder and were examined in the proceedings | D01 pp. 4–8: video transcripts dated September 21 and 22, 2006 | verified |
| S6 | A transcript in the Idaho Supreme Court opinion refers explicitly to *Scream* | D01 p. 6: "We're gonna be just like Scream except real life" (Draper, September 21, 2006) | verified |
| S7 | Both were convicted of first-degree murder in separate trials and sentenced to life without parole | D02 p. 1 ("convicted during separate trials"; Draper "fixed life imprisonment"); D01 p. 2 (Adamcik "fixed life for first-degree murder"). Fixed life in Idaho is life without parole | verified |
| S8 | Draper's murder conviction was upheld in 2011; his conspiracy conviction was overturned | D02 p. 1: murder conviction and sentence affirmed; "The conviction for conspiracy to commit first degree murder is vacated and the case is remanded for a new trial on that charge" | verified ("overturned" = vacated, with a new trial ordered on that count) |
| S9 | Adamcik's convictions and sentences were affirmed in a substitute opinion, January 2012 | D01 p. 1: filed January 25, 2012, substitute opinion replacing that of November 29, 2011; "We affirm" | verified |
| S10 | *Dexter* premiered in 2006 | W1: first aired on Showtime October 1, 2006 | verified |
| S11 | Rising Sun is a small community on the Ohio River | gazetteer; Natural Earth rivers layer for the map | verified |
| S12 | In November 2009, Andrew Conley, 17, killed his brother Conner, 10 | D03 p. 4: confessed November 29, 2009, to killing his ten-year-old brother the evening before; age seventeen | verified |
| S13 | He confessed to police and pleaded guilty to murder | D03 pp. 4, 7: walked into the Rising Sun Police Department and confessed; pleaded guilty without a plea agreement on September 13, 2010 | verified |
| S14 | Sentencing examined his age, circumstances and mental health, and heard a reference to *Dexter* | D03 pp. 7–15 (five-day sentencing hearing) | verified |
| S15 | The 2021 opinion summarises testimony on his interest in crime programmes, including *Dexter* and *CSI*, and his identification with the central character | D03 p. 14: "Murafski also testified that Conley likes crime shows, like Dexter and CSI, and that Conley 'wanted to be just like [Dexter].'" | verified |
| S16 | Sentenced to life without parole in 2010 | D03 p. 15: sentence pronounced October 15, 2010 | verified |
| S17 | The Indiana Supreme Court upheld the sentence in 2012 | D04 p. 1: "We affirmed his sentence on direct appeal"; Conley v. State, 972 N.E.2d 864 (Ind. 2012) | verified |
| S18 | In 2021 the Court of Appeals ordered a new sentencing hearing for ineffective assistance of counsel | D03 p. 56: "affirm in part, reverse in part, and remand with instructions to conduct a new sentencing hearing" | verified |
| S19 | In March 2022 the Indiana Supreme Court rejected the claim and upheld the denial of post-conviction relief | D04 p. 1: decided March 23, 2022; "We hold Conley did not receive ineffective assistance of counsel and affirm the post-conviction court" | verified |
| S20 | *Grand Theft Auto* changed how millions of players experienced fictional cities | editorial framing, no figure given | verified as framing |
| S21 | Jaisen Lee Henning argued his experience of playing *GTA* was relevant to his mental state | D05 p. 2 (“believing he was merely following the goals of the video game”) | verified |
| S22 | In July 2007 he attempted to rob a business in Rocklin, California, and was apprehended | D05 pp. 3–5 (July 7, 2007, Rocklin Days Inn; apprehended after a police chase) | verified |
| S23 | The record describes extended gaming, serious substance use and hallucinations | D05 p. 3 (10-hour session of *GTA: San Andreas*; awake about a week on methamphetamine; hallucinating) | verified |
| S24 | Convicted of attempted robbery and several related offences | D05 p. 2 (burglary, attempted robbery, assault with a firearm, evading a police officer, possession of a sawed-off shotgun) | verified |
| S25 | He maintained he believed he was following the game's objectives | D05 p. 2 | verified |
| S26 | In October 2009 the Court of Appeal found errors in how the insanity plea was handled, held them not reversible, and affirmed | D05 pp. 1–3, 6 (filed 10/14/09; errors harmless given “abundant, uncontradicted evidence” of no factual basis for insanity; judgment affirmed). Four defence-obtained evaluations found no basis: pp. 6, 18–19 | verified |
| S27 | *The Town* (Ben Affleck) reached cinemas in September 2010; set in Boston | D06 p. 13, fn. 13: "released on September 17, 2010" | verified (director and setting: common knowledge; add W1 if wanted) |
| S28 | Two robberies of check-cashing businesses in Queens: February 2010, and almost two years later | D06 pp. 2–4: Pay-O-Matic check-cashing stores in Queens, February 24, 2010, and February 14, 2012, "almost two years later" | verified |
| S29 | *The Town* was released between the two robberies | D06 (September 17, 2010, between the two dates) | verified |
| S30 | At the 2013 trial the prosecution argued the film explained the differences between the robberies | D06 p. 18: trial began July 30, 2013; the Government's theory that *The Town* accounted for the change in modus operandi | verified |
| S31 | Four excerpts were admitted; three were shown, 67 seconds in all | D06 p. 5: "played three of four The Town movie clips admitted by the district court (lasting a total of one minute and seven seconds)" | verified |
| S32 | In March 2017 the majority found no abuse of discretion; one judge disagreed but found the error harmless and concurred in the judgment | D06 p. 2; Judge Torres concurring, p. 36: "I disagree with the majority's conclusion … Because, however, the admission of the clips constituted harmless error, I respectfully concur in the judgment" | verified |
| S33 | Convictions of Akeem Monsalvatge and Edward Byam upheld; part of Derrick Dunkley's judgment reversed and remanded for resentencing | D06 p. 2: Monsalvatge and Byam affirmed; Dunkley affirmed on Counts One, Four and Five, reversed on Counts Two and Three, remanded for resentencing | verified |
| S34 | *Natural Born Killers* (1994), Oliver Stone | D08: released to the public in 1994; Oliver Stone named as director | verified |
| S35 | In March 1995 Patsy Byers, working in a Ponchatoula convenience store, was shot in a robbery and left permanently paralysed | D08: "On March 8, 1995, Patsy Byers was shot during an armed robbery of a convenience store where she worked in Ponchatoula, Louisiana … rendered a paraplegic" | verified |
| S36 | The incident involved Sarah Edmondson; her companion Benjamin Darrus killed William Savage in a separate crime | D08: "Darrus had murdered William Savage during the course of an armed robbery in Mississippi" (March 7, 1995) | verified. Both opinions and the 2002 writ spell **Darrus**; press reports usually spell **Darras**. The film follows the court record |
| S37 | Byers's suit alleged the defendants were inspired by the film and sought to hold the director and production interests responsible | D07, D08: suit against Oliver Stone, Time Warner Entertainment, Alcor Film & TV and Jane and Don Productions | verified |
| S38 | In 1998 the appellate court allowed the claim against the Hollywood defendants to proceed | D07: dismissal on no cause of action "reversed and the matter is remanded … for further proceedings" | verified |
| S39 | In 2002 the Court of Appeal upheld the dismissal of the claims; after examining the film, it found no incitement | D08: summary judgment "dismissing … Oliver Stone is affirmed"; "Based on our viewing of the film, we conclude that nothing in it constitutes incitement" | verified |
| S40 | In 2020 the APA reaffirmed there was insufficient scientific evidence of a causal link between violent video games and violent behaviour | R01 p. 1: "Attributing violence to violent video gaming is not scientifically sound and draws attention away from other factors"; p. 2: "Insufficient research has examined whether violent video game use causes lethal violence." The same resolution calls the link between violent games and *aggression* "one of the most studied and best established", which the narration's next sentence (aggression research is not proof of serious criminal violence) reflects fairly | verified as a fair summary. Keep "reaffirmed" (a revision that kept the position); the "entertainment" sentence is the film's own framing |
| S41 | Spans: *Scream* → Idaho "ten years later"; *Dexter* → Indiana "three years after its premiere"; *The Town* → appeal "seven years later"; NBK → crime "the following year" | 1996 → 2006; 2006 → 2009; 2010 → 2017; 1994 → 1995 | verified |
| S42 | On screen (03:35): "2007 convictions" for Draper and Adamcik | D01: Adamcik convicted June 8, 2007. Draper's conviction date is not in D02 | **needs source for Draper**, or label the card "2007: Adamcik convicted" |
| S43 | On screen (08:13): GRAND THEFT AUTO: SAN ANDREAS / RELEASED 2004 | W1 for 2004; D05 p. 3 for the edition | verified |
| S44 | On screen (06:44): Conley timeline cards 2010, 2012, 2021, 2022 | S16–S19 | verified |
| S45 | On screen (Ch IV): NYPD surveillance image of the second robbery, Queens, February 14, 2012, with callouts LIFELIKE MASK, POLICE-STYLE JACKET, POLICE BADGE | D06: the 2012 robbers wore "police‐uniform disguises and lifelike 'special‐effects' masks", "blue police jackets … bearing the police shield on the left side of the chest", "police badges"; the robber without a cap "appeared to be a bald man with a goatee" (the mask). The image was released by the NYPD after the robbery (QNS, February 27, 2012: "Images courtesy NYPD"). The face in it is a mask, so it names no defendant | verified (callouts); image source: H06, to confirm |
| S46 | Names under photographs: Cassie Jo Stoddart, Andrew Conley, Conner Conley, Patsy Byers, Sarah Edmondson, Benjamin Darrus | filmmaker's grouping by chapter plus context: Andrew Conley in custody (the case's only defendant); Conner Conley (the case's only child); Patsy Byers (survivor, seated against a wheelchair headrest; D08: left paraplegic); booking photographs of a woman and a man (the two defendants of D07; the woman is Edmondson). Never from facial features | identified by the filmmaker's grouping and the context above; original publishers unknown (found via Google image search, 2026-12-06), so no photo credit |
| S47 | On screen (Ch V): DEFENDANT · BYERS v. EDMONDSON under Sarah Edmondson and Benjamin Darrus; Ch II: 17 YEARS OLD, CONFESSED TO POLICE, PLEADED GUILTY TO MURDER · 2010; Ch V: PONCHATOULA, LOUISIANA · MARCH 1995 | D07 caption (Sarah Edmondson, et al.; "the shooting of plaintiff, Patsy Byers (Byers) by Sarah Edmondson (Edmondson) and Benjamin Darrus (Darrus)"); S12, S13 (guilty plea September 13, 2010); S35 | verified |
| S48 | On screen (Prologue cold open, 00:00–00:14): RECORDED ON VIDEO · SEPTEMBER 21, 2006; Q1 attributed to BRIAN DRAPER, A DAY BEFORE THE MURDER OF CASSIE JO STODDART / QUOTED IN STATE v. ADAMCIK · IDAHO SUPREME COURT · 2012; COURT RECORD · TESTIMONY ABOUT ANDREW CONLEY, 17 with “…wanted to be just like [Dexter].” / CONLEY v. STATE · INDIANA COURT OF APPEALS · 2021; IDAHO 2006, INDIANA 2009, CALIFORNIA 2007, NEW YORK 2012, LOUISIANA 1995 over the five works' key art; narration 00.0 "Five real cases where fiction ended up in court. And one question."; FIVE REAL CASES. ONE QUESTION. | Q1, S5, S6 (D01 p. 6, recorded September 21, 2006); S3 (murdered the night of September 22–23, 2006: a day later); S9 (D01 is the Idaho Supreme Court's 2012 Adamcik opinion); Q2 (D03 p. 14, the court's summary of testimony; only the inner quotation, with the court's bracket, is shown, and the ellipsis marks the cut); S12 (age 17), S18 (D03, 2021); places and years: S2–S3, S11–S12, S22, S28–S30 (the 2012 robbery is the one the prosecution tied to the film), S35; five cases, and fiction in court in each: S5–S6 (recordings examined in the Idaho proceedings), S14–S15 (Dexter at Conley's sentencing), S21 (GTA in Henning's defence), S30–S31 (The Town clips shown to the jury), S37–S39 (NBK in Byers's suit) | verified |
| S49 | On screen (Chapter III, 08:42): PEOPLE v. HENNING · THE VERDICT / A jury convicted Henning of: burglary, attempted robbery, assault with a firearm, evading a police officer, possession of a sawed-off shotgun | D05 p. 2, as S24 (the offences listed in the court's own order) | verified |
| S50 | On screen (Chapter II, 06:34): D03 p. 15, highlighted: “the trial court held a pronouncement of sentence hearing on October 15, 2010.” | D03 p. 15, as S16 (quoted from the page shown) | verified |
| S51 | The litigation raised a First Amendment question: can a fictional film be held legally responsible when someone allegedly imitates its violence? (block 05.4) | D08: the Stone/Warner defendants sought dismissal "on the basis that the film was protected speech under the First Amendment of the United States Constitution"; D08 then sets out the First Amendment and the incitement test; D07 the same defence in 1998 | verified |

## Quotes

On-screen highlights of court text are quotations: reproduce the court's words exactly, never stitch passages,
and mask violent detail that the story does not need.

| ID | Speaker | Passage | Source | Status |
|---|---|---|---|---|
| Q1 | Brian Draper, video transcript reproduced by the court | "We're gonna be just like Scream except real life terms." | D01 p. 6 | verified (the sentence runs onto the next printed line; quote and light it whole); show this sentence only, mask every other line |
| Q2 | Indiana Court of Appeals | "Conley likes crime shows, like Dexter and CSI, and that Conley 'wanted to be just like [Dexter].'" | D03 p. 14 | verified |
| Q3 | Second Circuit | "played three of four The Town movie clips admitted by the district court (lasting a total of one minute and seven seconds)" | D06 p. 5 | verified |
| Q4 | Louisiana Court of Appeal | "Based on our viewing of the film, we conclude that nothing in it constitutes incitement." | D08 | verified |
| Q5 | American Psychological Association, Resolution on Violent Video Games (2020) | "Attributing violence to violent video gaming is not scientifically sound" | R01 p. 1 | verified; the sentence continues ("and draws attention away from other factors"), so the screen ends it with an ellipsis; on screen as typed text with the source line, not an image of APA's page (APA's copyright: a short quotation, fair use is the producer's call) |
| Q6 | Louisiana Court of Appeal, quoting Byers's amended petition | "The new allegations asserted that Edmondson and Darrus “went upon a crime spree culminating in the shooting and permanent injury to Patsy Ann Byers as a result of seeing and becoming inspired by the movie ‘Natural Born Killers’ produced, directed and distributed by the Hollywood defendants.”" | D07 (Caselaw Access Project text; the OCR page mark before "permanent" removed) | verified; whole sentence, typeset as court text (Chapter V) |

## Numbers and data

| ID | Figure as shown | Unit, date, geography | Source | Status |
|---|---|---|---|---|
| N1 | 4 excerpts admitted, 3 shown, 67 seconds | 2013 federal trial | D06 p. 5 | verified |
| N2 | Ages 16 (Stoddart), 17 (Conley), 10 (Conner Conley) | at the time of the crime | D01, D03, D04 | verified |

## Right of reply

Every person named is named in a published court opinion, and the film reports what the courts found. The film
names victims (Cassie Jo Stoddart, Conner Conley, Patsy Byers, William Savage): keep their names as the courts give
them and say nothing about them beyond the record. From 2026-12-06 the filmmaker chose to show photographs of
Cassie Jo Stoddart, Conner Conley and Patsy Byers (natural colour, one respectful portrait each; none from the crime)
and of the defendants; there is none of William Savage. Who each photograph shows rests on the filmmaker's grouping
and on context in the picture (custody clothing, a booking backdrop, the only child or the only woman defendant in a
case), never on reading a face; the source of each photograph is still to be confirmed (S46).

## Corrections log

- 2026-12-05: register built from the production script (v1).
- 2026-12-05: fact check against D01–D04 and D06–D08. No narration change needed. "Darrus" kept (the court
  record's spelling). Open: Draper's conviction year (on-screen card).
- 2026-12-05: R01 checked against the APA resolution (2020 revision) supplied by the user. Block 06.2 is a fair
  summary; no change. Q5 added for the on-screen quotation.
- 2026-12-05: Q1 completed: the sentence ends "real life terms." on the next printed line of D01 p. 6.
- 2026-12-06: photographs of people and key art added at the filmmaker's request (S45–S47). Not used: the two
  Chapter I photographs of adult men in prison and the courtroom photograph of a teenager (nothing in the pictures
  says whether they show Brian Draper or Torey Adamcik: held until the filmmaker names each with its source); the
  GTA IV cover (Henning played *San Andreas*, D05 p. 3; GTA IV came out in 2008, after the July 2007 incident); the
  NBK Director's Cut cover (a later release); the photograph of a man in a grey hooded sweatshirt (no caption says
  who he is); duplicates and low-resolution copies.
- 2026-12-06: the filmmaker found the supplied photographs through a Google image search in Chrome; original
  publishers unknown; fair use is the filmmaker's decision. S46 closed on that basis: no photo credit for H01–H05.
- 2026-12-06: cold open added before the narration (S48): Q1 and the inner quotation of Q2 as text (no voice reads a
  real person's words), the five works' key art with each case's place and year, and a closing card. At the
  filmmaker's request a narration line (block 00.0, Ryan) runs over the montage and the card. Block 00.1 moved from
  00:12 to 00:16; nothing after 00:38 moved.
- 2026-12-06: QA pass before the final master. Chapter III's conviction card listed no offences for 15 s: it now
  lists the five from D05 p. 2 (S49); its old date line "JULY 2007" was the incident, not the verdict, and is gone.
  Chapter II's third use of the courthouse photograph (P12) under "Conley was sentenced" is now the sentencing
  sentence on D03 p. 15 (S50). The Andrew Conley name card now writes on as his shot opens. No narration changed.
  Caption proofread against this register: every name matches; the First Amendment line had no row of its own
  and now has one (S51).
