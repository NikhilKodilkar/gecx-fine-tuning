**What ran:** Gold-as-pred C2 self-test on val / test_iid / test_novel (naive amount-only + C2-full).
**Headline:** C2-full gold invented share = 0% on all three splits.
**Caveat:** If any gold flags appear below, the checker is wrong (spoken forms / phrasing).


## Results

### Mode: `amount_only_naive`

| Split | N | Flagged | Share |
|---|---:|---:|---:|
| val | 192 | 13 | 6.77% |
| test_iid | 184 | 13 | 7.07% |
| test_novel | 205 | 14 | 6.83% |

### Mode: `c2_full`

| Split | N | Flagged | Share |
|---|---:|---:|---:|
| val | 192 | 0 | 0.00% |
| test_iid | 184 | 0 | 0.00% |
| test_novel | 205 | 0 | 0.00% |

## Flagged gold cases (should be empty)

### HC-0439 fields=['amount']
- field `amount` value=`$108.53` said_summary=True said_transcript=True
  - summary: Marlene called Willow Bend Medical Group for her mother Ruth Halvorsen (DOB 1948-04-28), asking for a Friday routine checkup with Dr. Cremin-Stamm and questions about her gabapentin. Marlene confirmed Summit Care Insurance; a possible balance near $108.53 was mentioned. No appointment was booked, an
  - transcript: Good morning, Willow Bend Medical Group, this is Dana at the front desk. How can I help?
Yeah, hi. I'm calling for my mother, she needs to get in to see Dr. Cremin-Stamm. She's been trying to get an appointment for weeks and nobody's called her back.
I'm sorry to hear that. Let me see what I can do. Can I get the patient's name and date of birth?
Her name is Ruth Halvorsen, date of birth April 28th, 1948.
Thank you. And your name, since you're calling on her behalf?
I'm her daughter, Marlene. I 

### HC-0908 fields=['amount']
- field `amount` value=`$511.59` said_summary=True said_transcript=True
  - summary: Marcus Whitfield called Pinecrest Family Health to transfer his lisinopril to Greenleaf Drugstore. Dana noted a prior balance of $511.59 and asked him to confirm the Summit Care Insurance copay with Greenleaf first. He agreed to call Greenleaf, then call back so the transfer from Dr. Runolfsson can 
  - transcript: Thanks for calling Pinecrest Family Health, this is Dana. How can I help?
Hi Dana, I need to get my lisinopril moved to a different pharmacy. My name's Marcus Whitfield, date of birth March 3rd, 1978.
Sure thing, Marcus. Let me pull up your chart. I see you're with Dr. Runolfsson. You want to transfer the lisinopril somewhere new?
Yes, please. I just moved, so the old pharmacy is too far. I'd like it sent to Greenleaf Drugstore.
Greenleaf Drugstore. Got it. And your insurance is still Summit Car

### HC-1206 fields=['amount']
- field `amount` value=`$126.50` said_summary=True said_transcript=True
  - summary: Marcus Bell called Cedar Grove Primary Care about a $126.50 balance from a Friday visit with Dr. Jones after Blue Peak Coverage processed it, and asked to set up a payment plan. The agent noted $50 monthly, billed by mail to the phone on file, but Mr. Bell must complete and e-sign the patient portal
  - transcript: Thanks for calling Cedar Grove Primary Care, this is Renee. What can I help you with?
Yeah, hi. I got a bill in the mail and I'm honestly pretty frustrated about it. It says I owe a hundred and twenty-six fifty from a visit on Friday.
I'm sorry to hear that. Let me pull up the account. Can you give me the patient's full name and date of birth?
It's Marcus Bell, date of birth 03/14/1988.
Thanks, Mr. Bell. Okay, I see the balance here — one hundred twenty-six dollars and fifty cents from the Frida

### HC-1321 fields=['amount']
- field `amount` value=`$808.46` said_summary=True said_transcript=True
  - summary: Marcus Webb called Pinecrest Family Health to dispute an $808.46 charge posted Monday for a visit with Dr. Hills, saying Anchor Health Assurance should have covered part of it. The agent found the claim was submitted without the member ID and opened a billing dispute, placing a hold on the charge. T
  - transcript: Thanks for calling Pinecrest Family Health, this is Dana at the billing desk. How can I help?
Yeah, hi. I'm calling about a charge on my account that's completely wrong. Eight hundred and eight dollars and forty-six cents? For what?
I'm sorry to hear that. Let me pull up your account. Can I get your full name and date of birth?
It's Marcus Webb. Date of birth, uh, March 14th, 1982.
Thank you, Mr. Webb. Give me just a moment while I look at your account here.
Sure, take your time. Not like I've b

### HC-1336 fields=['amount']
- field `amount` value=`$832.49` said_summary=True said_transcript=True
  - summary: A caregiver called Cedar Grove Primary Care to set up a payment plan for her mother's $832.49 balance tied to a Thursday visit with Dr. Erdman, with coverage through Lakeside Benefits. Because the plan needs the patient's own authorization or a signed release, and no monthly amount was agreed, the c
  - transcript: Thanks for calling Cedar Grove Primary Care, this is Renee. How can I help?
Yeah, hi. I'm calling about my mom's bill. She got a statement saying she owes eight hundred thirty-two dollars and forty-nine cents. We need to set up a payment plan. This is way more than we expected.
I'm sorry about the surprise there. Let me pull up the account. Can I get the patient's name and date of birth?
It's for my mother. Her date of birth on file is June second, nineteen seventy-eight.
Got it. And your name, 

### HC-1363 fields=['amount']
- field `amount` value=`$421.56` said_summary=True said_transcript=True
  - summary: Marcus Bell called Pinecrest Family Health about a $421.56 outstanding balance on a statement dated Friday, tied to a visit with Dr. Olson and labs, with levothyroxine also listed. The agent could not provide a line-item breakdown or confirm any Summit Care Insurance denial. Marcus was told to check
  - transcript: Thanks for calling Pinecrest Family Health, this is Dana. How can I help you?
Hi Dana, I got a statement in the mail and I wanted to ask about an outstanding balance. It says four hundred twenty-one dollars and fifty-six cents.
Sure, I can look into that. Can you confirm your full name and date of birth?
It's Marcus Bell, date of birth March 14th, 1982.
Thanks, Marcus. I see the statement dated last Friday. It shows a balance of four hundred twenty-one dollars and fifty-six cents with Summit Car

### HC-1369 fields=['amount']
- field `amount` value=`$566.58` said_summary=True said_transcript=True
  - summary: Dana Whitfield (DOB 1991-05-22) called Pinecrest Family Health asking about an outstanding balance of $566.58 on a statement dated Tuesday, listing Summit Care Insurance as payer and a gabapentin prescription under Dr. Ledner. The agent confirmed the patient responsibility and agreed to mail an item
  - transcript: Thanks for calling Pinecrest Family Health, this is Marisol. How can I help you today?
Hi, um, I got a bill and I'm not really sure what it's for. It says I owe something like five hundred and sixty-six dollars?
I can look into that for you. Can I get your full name and date of birth?
Yeah, it's Dana Whitfield. Date of birth is May twenty-second, nineteen ninety-one.
Got it, Dana. And just to confirm, you're asking about an outstanding balance of five hundred sixty-six dollars and fifty-eight ce

### HC-1411 fields=['amount']
- field `amount` value=`$387.18` said_summary=True said_transcript=True
  - summary: Dana Voss, caregiver for Eleanor Voss (DOB 1975-09-12), called Maple Ridge Family Medicine to request an itemized statement for a $387.18 charge from a Wednesday visit, to see what Blue Peak Coverage covered. The agent agreed to mail the statement to the patient, listing Dr. Lehner, service date, co
  - transcript: Thanks for calling Maple Ridge Family Medicine, this is Tessa. How can I help?
Hi, yeah, I'm calling about my mom's bill. She got a charge for three eighty-seven eighteen and we're not sure what it's for. Can we get an itemized statement?
Sure, I can look into that. Who's the patient?
It's for my mother, but I handle her stuff. Her name is... hold on, it's Eleanor, Eleanor Voss.
Okay, Eleanor Voss. And your name?
I'm her daughter, Dana Voss.
Got it. And for verification, can you give me the date

### HC-1439 fields=['amount']
- field `amount` value=`$669.09` said_summary=True said_transcript=True
  - summary: Marcus Bell called Silver Oak Walk-In to dispute a $669.09 charge from Friday, saying Anchor Health Assurance should have covered part of it. The agent said it was billed as self-pay, though Dr. Herzog ordered albuterol and a breathing treatment. Bell, date of birth 1963-10-09, was told to call Anch
  - transcript: Silver Oak Walk-In, this is Tanya. How can I help?
Yeah, I need to dispute a charge. Six hundred sixty-nine dollars and nine cents. That's way too much for a walk-in visit.
Okay, I can look into that. Can I get your name and date of birth?
It's Marcus Bell. Date of birth is October ninth, nineteen sixty-three.
Mm-hm, one moment. Let me pull up the account... Okay, I see the charge. It's from Friday, six sixty-nine oh nine. What's the issue exactly?
I have Anchor Health Assurance. They should've 

### HC-2333 fields=['amount']
- field `amount` value=`$756.71` said_summary=True said_transcript=True
  - summary: A patient called Silver Oak Walk-In asking whether Dr. Goodwin is out of network for Blue Peak Coverage for a visit around Tuesday. The agent confirmed Dr. Goodwin is out of network, with a self-pay estimate of $756.71, and said the patient must contact Blue Peak Coverage directly about out-of-netwo
  - transcript: Thanks for calling Silver Oak Walk-In, this is Dana. How can I help?
Yeah, I need to know if Dr. Goodwin is covered under my plan. I've been on hold forever already, so this better be quick.
I can check on that for you. Which insurance plan are you using?
Blue Peak Coverage. And I want to see Dr. Goodwin on Tuesday, so I need a straight answer.
Let me pull up the plan. Can I get your date of birth to verify?
It's January thirteenth, nineteen sixty-five. This shouldn't take this long, honestly.
T

### HC-2412 fields=['amount']
- field `amount` value=`$777.31` said_summary=True said_transcript=True
  - summary: Marcus Whitfield (DOB 1965-05-20) called Cedar Grove Primary Care asking for help understanding a Summit Care Insurance EOB showing $777.31 patient responsibility for a Friday visit with Dr. Collier. The agent could not see an itemized breakdown, so she advised him to call Summit Care member service
  - transcript: Thanks for calling Cedar Grove Primary Care, this is Renee. How can I help?
Hi Renee. Um, I got a letter from my insurance and I'm a little confused about it. I was hoping someone could walk me through it.
Sure, I can try to help. Can I get your name and date of birth first?
Yeah, it's, uh, Marcus Whitfield. Date of birth is May twentieth, nineteen sixty-five.
Okay, Marcus, I've got your chart pulled up. What's the letter about?
It's an EOB from Summit Care Insurance. It says I owe seven hundred

### HC-2577 fields=['amount']
- field `amount` value=`$640.22` said_summary=True said_transcript=True
  - summary: Marcus Bell called Cedar Grove Primary Care to reschedule his Monday appointment with Dr. Weissnat, preferring a Tuesday or Thursday. The visit is a levothyroxine follow-up, and his estimated responsibility with Blue Peak Coverage is $640.22. Because he lacked his member ID, he will call back to com
  - transcript: Thanks for calling Cedar Grove Primary Care, this is Renee. How can I help?
Hi, I need to reschedule an appointment I have with Dr. Weissnat.
Sure, I can look into that. Can I get your name and date of birth?
It's Marcus Bell, and my date of birth is March 13, 1988.
Got it, Marcus. Let me pull up your chart. I see an appointment with Dr. Weissnat on Monday. Is that the one you want to move?
Yes, that's the one. Monday doesn't work for me anymore.
No problem. Do you have a preference for the new 

### HC-2652 fields=['amount']
- field `amount` value=`$666.06` said_summary=True said_transcript=True
  - summary: A caregiver called Maple Ridge Family Medicine to cancel Eleanor Vance's Friday appointment with Dr. Beatty; no replacement was requested. The clinic noted her Summit Care Insurance coverage and a $666.06 balance tied to the visit. Because the caregiver lacked billing details, the clinic will call E
  - transcript: Maple Ridge Family Medicine, this is Denise. How can I help you?
Hi, I'm calling on behalf of my mother. She needs to cancel an appointment she has with Dr. Beatty.
I can help with that. Let me pull up the chart. Can you give me your mother's full name and date of birth?
Yes, it's Eleanor Vance. Her birthday is March 4, 1948.
Thank you. I see she has an appointment with Dr. Beatty this Friday. Is that the one you want to cancel?
That's the one. She wants to cancel it.
Okay. And you're not lookin

### HC-0411 fields=['amount']
- field `amount` value=`$585.24` said_summary=True said_transcript=True
  - summary: Marcus Webb (DOB May 7, 1969) called Riverstone Family Practice to cancel his Tuesday appointment with Dr. Lindgren and declined a replacement. The agent noted his omeprazole prescription and $585.24 balance but submitted only a cancellation request, since the scheduling team must finalize it. The t
  - transcript: Thanks for calling Riverstone Family Practice. This is Dana. How can I help you today?
Yeah, hi. I need to cancel an appointment I have with Dr. Lindgren. It's for Tuesday.
I'm sorry to hear that. I can help with canceling. Let me pull up the chart. Can you give me the patient's full name and date of birth?
It's under Marcus Webb. Date of birth is May seventh, nineteen sixty-nine.
Let me verify. Marcus Webb, DOB May seventh, nineteen sixty-nine. And you mentioned Tuesday with Dr. Lindgren, corre

### HC-0811 fields=['amount']
- field `amount` value=`$180.13` said_summary=True said_transcript=True
  - summary: Marcus Whitfield (DOB 1962-01-26) called Silver Oak Walk-In to refill his omeprazole, to be sent to Cornerstone Pharmacy, with Dr. Raynor as provider on file. The agent could not process it because of an outstanding $180.13 balance from a Monday visit. The agent said someone would follow up about th
  - transcript: Silver Oak Walk-In, this is Dana. How can I help?
Yeah, hi — I need my omeprazole refilled. I've been trying to get this done for days and it keeps not happening.
I'm sorry to hear that. Let me pull up your chart. Can I get your name and date of birth?
It's Marcus Whitfield. Date of birth is January twenty-sixth, nineteen sixty-two.
Thanks, Mr. Whitfield. I see you here. Provider on file is Dr. Raynor. And you're looking for a refill of the omeprazole?
Yes. Same dose I've always been on. I don't

### HC-0922 fields=['amount']
- field `amount` value=`$616.69` said_summary=True said_transcript=True
  - summary: Dana Whitfield called Cedar Grove Primary Care with a clinical question about her metformin, prescribed by Dr. Stamm, and possible refill; she reported morning dizziness. The agent said metformin is usually covered under her Blue Peak Coverage plan, though she once received a $616.69 bill. The agent
  - transcript: Thanks for calling Cedar Grove Primary Care, this is Marcy. How can I help you?
Hi, yeah, I had a question about my metformin. I've been on it a while and I'm not sure if I should keep taking it the way I have been.
Sorry, I mean, it's the metformin Dr. Stamm prescribed.
No worries. Let me pull up your chart. Can I get your name and date of birth?
Sure, it's Dana Whitfield, and my birthday is March 4th, 1978.
Thanks, Dana. I see Dr. Stamm is your provider here at Cedar Grove. So this is a clinic

### HC-1365 fields=['amount']
- field `amount` value=`$428.47` said_summary=True said_transcript=True
  - summary: Dana Whitfield (DOB 1967-12-01) called Pinecrest Family Health about a $428.47 balance on a statement dated Friday, billed to Northstar Health Plan. The balance followed a visit with Dr. Volkman and thyroid labs for levothyroxine. The agent agreed to mail an itemized statement within two business da
  - transcript: Thanks for calling Pinecrest Family Health, this is Margo. How can I help you today?
Hi Margo. I got a statement in the mail and I just want to check on a balance. It says I owe four hundred twenty-eight dollars and forty-seven cents.
Okay, I can look into that for you. Can I get your full name and date of birth?
Sure, it's Dana Whitfield. Date of birth is December first, nineteen sixty-seven.
Got it, Ms. Whitfield. And the statement you're looking at, do you happen to have the date that's print

### HC-1370 fields=['amount']
- field `amount` value=`$751.45` said_summary=True said_transcript=True
  - summary: Priya Raman called Harbor View Clinic about a $751.45 balance from a Monday statement billed to Summit Care Insurance. The agent explained the visit with Dr. Gusikowski and the albuterol prescription were applied to her deductible. A six-month payment plan was discussed, but Priya must complete a si
  - transcript: Thanks for calling Harbor View Clinic, this is Dana. How can I help you today?
Hi Dana. I'm calling about a bill I got. It says I owe seven hundred fifty-one dollars and forty-five cents, which seems way off. The statement was dated Monday.
I can look into that for you. Let me pull up your account. Can you confirm your name and date of birth?
Sure, it's Priya Raman, date of birth March 14, 1988.
Thank you, Priya. I see the balance of seven hundred fifty-one dollars and forty-five cents, and it l

### HC-1377 fields=['amount']
- field `amount` value=`$631.94` said_summary=True said_transcript=True
  - summary: Marcus Bell called Maple Ridge Family Medicine to dispute a $631.94 charge posted Monday for a visit with Dr. Simonis about his gabapentin refill, believing Evergreen Mutual Health should have covered part of it. The agent said no insurance payment was applied and could not tell if the claim was den
  - transcript: Thanks for calling Maple Ridge Family Medicine, this is Dana. How can I help?
Hi, yeah, I'm calling about a bill I got. There's a charge on my account for six hundred and thirty-one dollars and ninety-four cents, and I don't think it's right.
Okay, I can take a look at that. Can I get your full name and date of birth?
Sure, it's Marcus Bell. Date of birth is, um, April third, nineteen eighty-two.
Thanks, Marcus. Give me one second here... Okay, I see the account. So you're disputing a charge of 

### HC-1414 fields=['amount']
- field `amount` value=`$280.54` said_summary=True said_transcript=True
  - summary: Marcus Whitfield called Pinecrest Family Health requesting an itemized statement for a $280.54 bill from his Tuesday visit with Dr. Kassulke, which lists Northstar Health Plan but no breakdown. The agent agreed to mail the statement to the address on file, arriving in five to seven business days, an
  - transcript: Thanks for calling Pinecrest Family Health, this is Dana. How can I help?
Hi, yeah, I need an itemized statement. I got a bill for two hundred eighty dollars and fifty-four cents and I want to see what's actually on it.
Okay, I can help with that. Can I get your name and date of birth first?
Sure, it's Marcus Whitfield. Date of birth is, uh, July third, nineteen eighty-four.
Got it, Marcus. And you said the amount was two hundred eighty point five four?
Yeah. Two-eighty-fifty-four. It says North

### HC-2391 fields=['amount']
- field `amount` value=`$274.38` said_summary=True said_transcript=True
  - summary: Terry Alvarez called Willow Bend Medical Group to ask whether Dr. Hyatt is out of network for Northstar Health Plan, for a visit around Wednesday; date of birth on file is 1962-12-24. The agent confirmed Dr. Hyatt is out of network, so the visit would be billed as out of network with an estimated co
  - transcript: Willow Bend Medical Group, this is Dana. How can I help you today?
Hi, I'm calling about a visit I'm thinking about scheduling. I want to check whether Dr. Hyatt is in network for my plan.
Sure, I can look into that. Which insurance plan is it?
Northstar Health Plan.
Northstar Health Plan. And can I get your name and date of birth to pull up your record?
Yes, it's Terry Alvarez. Date of birth is December 24, 1962.
Thank you, Terry. Let me check Dr. Hyatt's status with Northstar. Just a moment.
O

### HC-2439 fields=['amount']
- field `amount` value=`$70.37` said_summary=True said_transcript=True
  - summary: Dana Ellison called Willow Bend Medical Group for her mother Margaret Ellison (DOB March 4, 1948), a patient of Dr. Walsh, to update her insurance to Lakeside Benefits starting Thursday. The clinic noted the plan change but could not activate it without the member ID, and flagged a $70.37 balance. D
  - transcript: Willow Bend Medical Group, this is Renee. How can I help?
Hi, I'm calling for my mother — she's a patient there with Dr. Walsh. I need to get her insurance updated on file. It's changing to Lakeside Benefits.
Okay, I can look into that. Are you on her HIPAA release? Because I can only discuss account details with authorized people.
I should be. I've handled her appointments before. My name's Dana.
Let me pull up the chart. What's her name and date of birth?
Margaret Ellison, born March 4th, 1948

### HC-2745 fields=['amount']
- field `amount` value=`$429.75` said_summary=True said_transcript=True
  - summary: A family member called Silver Oak Walk-In to cancel Margaret Chen's (DOB March 14, 1951) Friday appointment with Dr. Farrell. The clinic cancelled it with no replacement scheduled. A levothyroxine refill was left open, requiring a visit, and the endocrinologist referral stays active; a $429.75 balan
  - transcript: Thanks for calling Silver Oak Walk-In, this is Dana. How can I help?
Hi Dana, um, I'm calling on behalf of my mom. She has an appointment with Dr. Farrell on Friday and she needs to cancel it.
Okay, I can help with that. Let me pull up the chart. Can I get your mom's full name and date of birth?
Yeah, it's Margaret Chen, and her birthday is, uh, March 14th, 1951.
Got it. And can you confirm the spelling of the last name for me?
C-H-E-N.
Perfect, thank you. I see the Friday appointment with Dr. F

### HC-2940 fields=['amount']
- field `amount` value=`$233.80` said_summary=True said_transcript=True
  - summary: Dana Whitfield (DOB June 26, 1970) called Cedar Grove Primary Care to move her Tuesday appointment with Dr. Jakubowski to another weekday. Renee noted a $233.80 balance and Summit Care Insurance, and said the visit could not be moved until Whitfield verifies her phone number. Whitfield will call bac
  - transcript: Thanks for calling Cedar Grove Primary Care. This is Renee. How can I help?
Hi, yes, I need to move my appointment with Dr. Jakubowski. It's on Tuesday and I can't make that day anymore.
I'd like something on a different weekday, if you have anything.
Okay, I can look at that. Let me pull up the chart. Can I get your name and date of birth?
Sure. It's Dana Whitfield. Date of birth is June 26, 1970.
Thank you, Ms. Whitfield. And you're on Summit Care Insurance, correct?
Yes, Summit Care. That's r

### HC-1475 fields=['amount']
- field `amount` value=`$414.44` said_summary=True said_transcript=True
  - summary: Harold Whitfield (DOB 1953-07-15) called Maple Ridge Family Medicine to request an itemized statement for a $414.44 balance from his Monday visit with Dr. Sauer, where his gabapentin was adjusted. The balance is patient responsibility after Summit Care Insurance processed it. The statement will be m
  - transcript: Thanks for calling Maple Ridge Family Medicine, this is Renee. How can I help?
Hi Renee. I'm calling because I got a bill for four hundred fourteen dollars and forty-four cents, and I'd like an itemized statement. I don't remember anything costing that much.
I can look into that for you. Can I get your name and date of birth?
It's Harold Whitfield, and my date of birth is July fifteenth, nineteen fifty-three.
Thank you, Mr. Whitfield. I see the visit here. That was Monday with Dr. Sauer, correct

### HC-2203 fields=['amount']
- field `amount` value=`$553.57` said_summary=True said_transcript=True
  - summary: A caregiver called Willow Bend Medical Group for patient Dolores Vandenberg (DOB March 4, 1951) to ask whether Dr. Gorczany is out of network for Evergreen Mutual Health before a visit around Thursday. The clinic confirmed Dr. Gorczany is in network, with an estimated patient responsibility of $553.
  - transcript: Thanks for calling Willow Bend Medical Group, this is Marisol. How can I help?
Hi there! I'm calling for my mom, actually. She's a patient there, and we're trying to figure out some insurance stuff before a visit we're hoping to schedule.
Sure, happy to help with that. Can I get the patient's name and date of birth to pull up the account?
Yeah, her name is Dolores Vandenberg, and her date of birth is March 4th, 1951.
Got it, let me pull that up... okay, I see her record. What's going on with the

### HC-0029 fields=['amount']
- field `amount` value=`$124.61` said_summary=True said_transcript=True
  - summary: Ruth Calloway (DOB 1957-07-21) called Silver Oak Walk-In needing a video link and login steps for her Friday telehealth visit with Dr. Gibson. The agent could not generate a link because the telehealth module was down, and noted her Lakeside Benefits coverage, a $124.61 balance, and omeprazole. The 
  - transcript: Silver Oak Walk-In, this is Dana. How can I help?
Hi. I have a telehealth visit with Dr. Gibson on Friday, and I need help getting set up. I don't know where the video link is or how to log in.
I can help with that. Let me pull up your chart. Can I get your full name and date of birth?
It's Ruth Calloway. Date of birth July 21, 1957.
Thanks, Ruth. I see the Friday visit with Dr. Gibson. Let me check the telehealth portal settings so I can walk you through the link and login steps.
Okay. I tried 

### HC-0502 fields=['amount']
- field `amount` value=`$546.26` said_summary=True said_transcript=True
  - summary: A family member called Pinecrest Family Health to request a refill of Rosa Delgado's amlodipine, prescribed by Dr. Labadie. The refill requires prior authorization from her payer, Lakeside Benefits, with a cost of $546.26 without approval. The agent escalated the prior authorization to the clinical 
  - transcript: Pinecrest Family Health, this is Tanya. How can I help?
Hi, I'm calling for my mother. She needs a refill of her amlodipine.
Mm-hm, I can look into that. What's her name and date of birth?
It's Rosa Delgado, March 2, 1951.
One moment. ... Okay, I see her chart. Dr. Labadie is her provider. Which pharmacy should I send the refill to?
The Lakeside Pharmacy on Main. That's where she usually goes.
Let me check the request. ... Hmm, it looks like this one needs a prior authorization from her insuranc

### HC-0506 fields=['amount']
- field `amount` value=`$25.97` said_summary=True said_transcript=True
  - summary: Harold Simmons (DOB 1949-09-11) called Brightpath Community Clinic to refill his lisinopril. The agent said the refill needs prior authorization from Blue Peak Coverage, so he forwarded a request to Dr. Gibson's team to submit it. The agent noted a possible $25.97 copay and said the clinic would cal
  - transcript: Thanks for calling Brightpath Community Clinic, this is Marcus. How can I help you today?
Hi, I need to get a refill on my lisinopril. I've been taking it for a while and I'm almost out.
I can help with that. Let me pull up your chart. Can you give me your name and date of birth?
Sure, it's Harold Simmons. Date of birth is September 11, 1949.
Got it, Mr. Simmons. Let me verify... okay, I see you here. And you're wanting a refill of your lisinopril, is that right?
Yes, that's the one. I usually g

### HC-0508 fields=['amount']
- field `amount` value=`$696.23` said_summary=True said_transcript=True
  - summary: Dana, a caregiver, called Silver Oak Walk-In because her mother's sertraline refill was rejected by the pharmacy. The payer on file, Anchor Health Assurance, requires prior authorization, which the office will submit for Dr. Johnston to review; the mother's date of birth is 1965-02-08. The cash pric
  - transcript: Thanks for calling Silver Oak Walk-In, this is Renee. How can I help?
Hi, yeah, I'm calling for my mom. She needs a refill on her sertraline and the pharmacy told her it's not going through.
Okay, I can look into that. Are you able to give me her name and date of birth?
Sure, it's under my mom's name — uh, and her date of birth is February 8th, 1965.
Got it, thanks. And just to confirm, you're her caregiver — can I ask your name for the chart note?
Yeah, I'm her daughter, Dana. She's had a hard 

### HC-0522 fields=['amount']
- field `amount` value=`$323.17` said_summary=True said_transcript=True
  - summary: Karen called Willow Bend Medical Group for her mother Eleanor Voss (DOB 4/12/1957), whose gabapentin refill from Dr. Harber needs prior authorization through Evergreen Mutual Health; the pharmacy quoted $323.17 out of pocket. The submission portal was down and Dr. Harber was out until Friday, so not
  - transcript: Willow Bend Medical Group, this is Denise. How can I help?
Hi, yeah, I'm calling for my mom. She needs her gabapentin refilled and it's been a nightmare. They told her at the pharmacy it's not going through.
Okay, I'm sorry to hear that. Let me pull up her chart. Can I get her full name and date of birth?
Yeah, it's Eleanor Voss. Date of birth, um, 4/12/1957.
Got it, Eleanor Voss, 4/12/57. And you are her...?
Daughter. Karen. I handle all her stuff.
Thanks, Karen. Let me look at the med list. Ok

### HC-0532 fields=['amount']
- field `amount` value=`$745.15` said_summary=True said_transcript=True
  - summary: A patient called Pinecrest Family Health for a refill of sertraline, date of birth 1959-06-29. The request from Dr. Hintz requires prior authorization from Anchor Health Assurance, and the pharmacy quoted $745.15 without it. The agent could not override the requirement but queued the prior authoriza
  - transcript: Pinecrest Family Health, this is Dana. How can I help?
I need a refill on my sertraline. I've been waiting on this for days.
Let me pull up your chart. Date of birth?
June twenty-ninth, fifty-nine.
Thank you. One moment while I check the prescription.
This is the third time I've called. It should just go through.
I see the request from Dr. Hintz. Mm-hm, it's flagging a prior authorization with Anchor Health Assurance.
A prior auth? For sertraline? That's ridiculous. I've been on it for years.
I 

### HC-0535 fields=['amount']
- field `amount` value=`$521.03` said_summary=True said_transcript=True
  - summary: Marcus Ellery called Harbor View Clinic to refill his albuterol inhaler from Dr. Hauck. The refill needs prior authorization from Lakeside Benefits, which quoted $521.03 without it. The clinic will submit the paperwork and call him back, likely by Wednesday; no appointment was booked.
  - transcript: Thanks for calling Harbor View Clinic, this is Dana. How can I help?
Yeah, hi. I'm trying to get my albuterol refilled and it's been a nightmare. I keep getting told different things.
I'm sorry about that. Let me pull up your chart. Can I get your full name and date of birth?
It's Marcus Ellery. Date of birth, uh, seven... seven fourteen, nineteen eighty-two.
Got it, Marcus. And you said albuterol — is this the inhaler you usually get from Dr. Hauck?
Yes, the inhaler. Dr. Hauck. I've been on it 

### HC-0536 fields=['amount']
- field `amount` value=`$315.04` said_summary=True said_transcript=True
  - summary: A family member called Silver Oak Walk-In to request an omeprazole refill for Harold Beckman (DOB March 2, 1949) from Dr. Stanton. The agent said Evergreen Mutual Health requires prior authorization, with about $315.04 out of pocket without approval. Dr. Stanton will submit the request, and the clin
  - transcript: Thanks for calling Silver Oak Walk-In, this is Dana. What can I help you with?
Hi, I'm calling for my father. He needs a refill on his omeprazole and we're out, so I wanted to see if Dr. Stanton can send it in.
Sure, I can look into that. Can you give me his full name and date of birth?
It's Harold Beckman, born March 2, 1949.
Got it. And the medication is omeprazole, correct? What strength and how often does he take it?
Yes, omeprazole. I think it's the 20 milligram, once a day in the morning.


### HC-0537 fields=['amount']
- field `amount` value=`$761.64` said_summary=True said_transcript=True
  - summary: Marcus Feld called Riverstone Family Practice about his amlodipine refill, which the pharmacy quoted at $761.64. The agent said the refill needs prior authorization from Lakeside Benefits and that Dr. Wilderman's prior auth team would submit it and call his cell with updates. If unresolved by Monday
  - transcript: Riverstone Family Practice, this is Dana. How can I help you?
Hi, yeah, I'm calling about my amlodipine refill. It's been... it's been a mess. I tried to pick it up and they told me it's gonna be like seven hundred dollars? That can't be right.
Oh no, I'm sorry to hear that. Let me take a look. Can I get your name and date of birth?
Yeah, it's Marcus Feld. Date of birth, uh, 4/12/1968.
Thanks, Marcus. Give me one moment while I pull up your chart... Okay, I see you're a patient of Dr. Wilderman'

### HC-0538 fields=['amount']
- field `amount` value=`$783.38` said_summary=True said_transcript=True
  - summary: Dana Whitfield called Cedar Grove Primary Care to refill her hydrochlorothiazide and learned it requires prior authorization from Anchor Health Assurance. The agent said Dr. Rath's office would submit the request, noting the medication could cost $783.38 without coverage. They agreed to call her bac
  - transcript: Thanks for calling Cedar Grove Primary Care, this is Marcus. How can I help?
Hi, I'm calling to get a refill on my hydrochlorothiazide. I've been out for a couple days and my pressure's been creeping up.
I'm sorry to hear that. Let me pull up your chart. Can you give me your name and date of birth?
Yeah, it's Dana Whitfield, date of birth March 14th, 1968.
Got it, Dana. I see you're established with Dr. Rath here at Cedar Grove. And your insurance on file is Anchor Health Assurance, correct?
Tha

### HC-1007 fields=['amount']
- field `amount` value=`$701.32` said_summary=True said_transcript=True
  - summary: Harold Whitfield (DOB 1945-12-31) called Cedar Grove Primary Care about a $701.32 charge from his Wednesday visit with Dr. Balistreri, saying Summit Care Insurance was not applied. He asked that the claim be reviewed or resubmitted. The agent escalated it to the billing supervisor and flagged his le
  - transcript: Thanks for calling Cedar Grove Primary Care, this is Renee. How can I help you today?
Hi Renee. I'm calling about a bill I got. It says I owe seven hundred and one dollars and thirty-two cents, and it looks like my insurance wasn't applied at all.
Okay, I'm sorry about that. Let me pull up your account. Can I get your name and date of birth?
Sure, it's Harold Whitfield, and my date of birth on file should be December 31st, 1945.
Thank you, Mr. Whitfield. I see the charge here for seven hundred a

### HC-1031 fields=['amount']
- field `amount` value=`$144.09` said_summary=True said_transcript=True
  - summary: Marcus Webb called Pinecrest Family Health about a $144.09 charge from his Monday visit with Dr. Hyatt for an albuterol refill, saying Summit Care Insurance was not applied. The agent found the claim was filed without insurance and flagged it for billing to review and resubmit. No payment is due now
  - transcript: Thanks for calling Pinecrest Family Health, this is Denise. How can I help?
Yeah, hi. I'm calling about a bill I got. It says I owe a hundred and forty-four dollars and nine cents, but my insurance should've covered it. Summit Care Insurance, they were supposed to be billed.
Okay, I can look into that. Let me pull up the account. Can I get your name and date of birth?
It's Marcus Webb. Date of birth, uh, March third, nineteen eighty-two.
Thanks, Mr. Webb. Give me just a second here... Okay, I se

### HC-1032 fields=['amount']
- field `amount` value=`$656.84` said_summary=True said_transcript=True
  - summary: A family member called Harbor View Clinic about a $656.84 charge for Robert Callahan (DOB March 12, 1951) from his Thursday visit with Dr. Will, saying Lakeside Benefits was not applied. The agent said the claim may have gone out without insurance or been rejected, and requested an urgent billing re
  - transcript: Thanks for calling Harbor View Clinic, this is Dana. How can I help?
Hi, yeah, I'm calling about my dad's bill. He was seen there last Thursday and we got a charge for six hundred fifty-six dollars and eighty-four cents.
Okay, I can look into that. Can I get the patient's name and date of birth?
It's Robert, Robert Callahan. His birthday is March 12, 1951.
Thanks. And what's the issue with the charge?
Well, the thing is his insurance should've covered it. He has Lakeside Benefits, and it looks l

### HC-1040 fields=['amount']
- field `amount` value=`$33.20` said_summary=True said_transcript=True
  - summary: Marcus Hale called Willow Bend Medical Group about a $33.20 charge from his Thursday visit with Dr. Abbott, where his albuterol was refilled, saying Evergreen Mutual Health was not applied. He asked that the claim be reviewed or resubmitted. The agent noted the account but could not confirm who woul
  - transcript: Thanks for calling Willow Bend Medical Group, this is Dana. How can I help?
Yeah, hi. I'm calling about a bill I got. It says I owe thirty-three dollars and twenty cents and my insurance was never applied to it. It's frustrating because I gave you guys my card at check-in.
I'm sorry about that. Let me pull it up. Can I get your name and date of birth?
It's Marcus Hale. Date of birth is March 4th, 1988.
Got it, Marcus. And which visit is this charge for?
It was last Thursday, I saw Dr. Abbott. I 
