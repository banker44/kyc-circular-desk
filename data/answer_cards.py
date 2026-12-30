"""Answer cards: plain-language answers to the questions trainees ask most.
Every card is written from the text of the RBI (Commercial Banks - KYC) Directions, 2025
(updated November 27, 2026) and cites the paragraph(s) it rests on.
'q' holds the ways people ask; 'refs' are paragraph numbers whose text is shown as proof."""

CARDS = [
 dict(id="kyc_basics", title="What KYC and CDD mean",
  q=["full form of kyc", "what does kyc stand for", "kyc full form", "what is kyc", "what is know your customer", "why do banks do kyc", "what is cdd", "what is customer due diligence",
     "meaning of kyc", "purpose of kyc norms", "explain kyc in simple words"],
  answer="""**KYC (Know Your Customer)** is how a bank makes sure it knows who it is dealing with, so that it is not used as a channel for **money laundering or terrorist financing**. The core of it is **Customer Due Diligence (CDD)**: identifying and verifying the customer and the **beneficial owner** from reliable, independent sources; understanding the **purpose and nature** of the relationship; and, for businesses, understanding their ownership and control (Para 5). After onboarding comes **ongoing due diligence** (monitoring transactions) and **periodic updation** of the records.""",
  refs=["Para 5 – definition of ‘Customer Due Diligence (CDD)’"]),

 dict(id="ovd", title="Documents accepted as proof of identity and address (OVDs)",
  q=["how many ovds are there", "number of officially valid documents", "is a ration card an ovd", "can pan be used as address proof", "school id card for kyc", "college id card valid for kyc", "job card as id proof", "utility bill older than two months", "is a bank passbook an ovd", "which documents are needed to open account", "documents needed to open an account", "what documents are accepted for kyc", "which documents can a customer give for identity and address proof",
     "list of officially valid documents", "what is an ovd", "is passport valid for kyc", "id proof documents for account opening",
     "can voter id be used for kyc", "is driving licence accepted", "is nrega job card valid", "npr letter kyc", "address proof documents"],
  answer="""An **Officially Valid Document (OVD)** is any one of these six:
1. Passport
2. Driving licence
3. Proof of possession of Aadhaar number
4. Voter's Identity Card issued by the Election Commission of India
5. Job card issued by NREGA, signed by a State Government officer
6. Letter issued by the National Population Register containing name and address

If the OVD does not show the **current address**, the bank may accept, *for address only*, a "deemed OVD" such as a utility bill not more than **two months old**, a property or municipal tax receipt, a pension payment order, or an employer's letter of allotment of accommodation (from listed categories of employers).

Documents **not on this list**, such as a ration card, a school or college ID, or PAN on its own, are **not OVDs**. PAN (or Form 60) is collected *in addition* to the OVD (Para 23).""",
  refs=["Para 5 – definition of ‘Officially Valid Document (OVD)’"]),

 dict(id="cdd_individual", title="What to obtain from an individual to open an account",
  q=["how do i open a fixed deposit", "documents to open fixed deposit", "what documents do i need to open an account", "kyc for recurring deposit", "what does the bank need to open a savings account for an individual", "documents for individual account opening",
     "cdd for individuals", "how to do kyc of an individual customer", "kyc requirements for opening an account",
     "what is required from a person to open bank account", "customer due diligence individual"],
  answer="""For an individual, the bank obtains (Para 23):
- **Identity and address**: the Aadhaar number (only where the customer wants a government benefit/subsidy, or gives it voluntarily), **or** proof of possession of Aadhaar (offline verification), **or** any OVD or its equivalent e-document, **or** the KYC Identifier with explicit consent to download records from CKYCR; **and**
- **PAN** or its equivalent e-document, or **Form No. 60** if the customer has no PAN; and
- any other documents the bank needs on the nature of business and financial status.

Each route has its own verification step: e-KYC authentication for Aadhaar, offline verification, digital-signature check plus live photo for e-documents, digital KYC for a physical OVD, and online retrieval from CKYCR for a KYC Identifier.""",
  refs=["Para 23(1)", "Para 23(5)"]),

 dict(id="aadhaar_mandatory", title="Is Aadhaar mandatory for KYC?",
  q=["is it true that aadhaar is compulsory for every account", "aadhaar compulsory for every account", "do we need to mask the aadhaar number", "redact aadhaar number on copy", "is aadhaar mandatory for kyc", "can the bank insist on aadhaar", "customer refuses aadhaar can we open account",
     "aadhaar compulsory for bank account", "account without aadhaar", "do i need aadhaar to open account"],
  answer="""**No.** The Direction says it in so many words: *"Aadhaar number is not mandatory for purposes of KYC"* (Para 23, Explanation 4).

A customer **must** give the Aadhaar number only if they want a **benefit or subsidy** under a scheme notified under section 7 of the Aadhaar Act. Otherwise they **may** give it voluntarily.

So a customer can complete KYC with **any other OVD**, such as a passport, driving licence, voter ID, NREGA job card or NPR letter, along with **PAN or Form 60** (Para 23).

If a customer submits proof of possession of Aadhaar where authentication isn't needed, the bank must ensure the **customer redacts or blacks out the Aadhaar number** (Para 23, Explanation 1).""",
  refs=["Para 23, Explanation 4", "Para 23, Explanation 1", "Para 23(1)"]),

 dict(id="pan_form60", title="PAN or Form 60",
  q=["is pan mandatory for opening account", "customer has no pan what to do", "what is form 60", "pan not available",
     "existing customer has not given pan", "what happens if customer does not submit pan", "pan verification",
     "can account be opened without pan"],
  answer="""The bank must obtain **PAN** (or its equivalent e-document) **or Form No. 60** from a person who has no PAN (Para 23, Para 76), and verify the PAN from the issuing authority's verification facility (Para 17(10)).

For **existing customers** (Para 43): if PAN/Form 60 is not submitted by the date the Central Government notifies, the bank **temporarily ceases operations** in the account, but only after an accessible notice and a reasonable opportunity to be heard. Relaxations apply for customers unable to provide it because of injury, illness or old-age infirmity (with enhanced monitoring). If a customer says in writing they do not want to submit PAN/Form 60, the bank closes the account after settling dues.""",
  refs=["Para 43", "Para 76"]),

 dict(id="periodic_updation", title="Periodic updation of KYC (re-KYC): how often",
  q=["how often should kyc be updated", "periodic updation frequency", "re kyc for high risk customers", "when is rekyc due",
     "kyc updation period for low risk", "medium risk kyc renewal", "kyc update every how many years", "periodicity of kyc review"],
  answer="""Periodic updation is risk-based, with these **minimum** frequencies, counted from account opening or the last KYC updation (Para 42(1)):

| Risk category | At least once every |
|---|---|
| High risk | **2 years** |
| Medium risk | **8 years** |
| Low risk | **10 years** |

For **low-risk individuals**, the bank must allow all transactions and complete the updation within **one year of it falling due or by June 30, 2026, whichever is later**, while monitoring the account (Para 42(2)).""",
  refs=["Para 42(1)", "Para 42(2)", "Para 5 – definition of ‘Periodic Updation’"]),

 dict(id="rekyc_process", title="How re-KYC is done when nothing (or only address) has changed",
  q=["what documents are needed for re kyc", "documents for kyc updation", "can kyc be updated at any branch", "re kyc at a different branch", "kyc documents expired at time of re kyc", "customer moved city how to update address in kyc", "customer shifted address update kyc", "nothing has changed in kyc what to do", "customer says no change in kyc details", "customer says no change in kyc what to do", "self declaration for kyc updation", "address changed at time of rekyc",
     "can rekyc be done online", "rekyc through atm or mobile app", "re kyc through business correspondent", "kyc updation without visiting branch"],
  answer="""For individuals (Para 42(3)):
- **No change**: a **self-declaration** through registered email, registered mobile, ATM, internet/mobile banking, letter, etc.
- **Only address changed**: self-declaration of the new address through the same channels; the bank must **verify it by positive confirmation within two months** (address verification letter, contact point verification, deliverables).
- Re-KYC can also be done through an **authorised Business Correspondent** after biometric e-KYC, through **Aadhaar OTP e-KYC** in non-face-to-face mode, or through **V-CIP**.

The bank must give an **acknowledgement** with the date of receipt and later an **intimation** of the date of updation (Para 42(5)). Banks may offer re-KYC **at any branch**, as per their Board-approved policy (Para 42(5)(iv)).

If the documents held are **not as per current CDD standards**, or their **validity has expired** at the time of periodic updation, the bank does the KYC process **as for a new customer** (Para 42(5)(i)).""",
  refs=["Para 42(3)", "Para 42(5)"]),

 dict(id="rekyc_notices", title="Reminders the bank must send for re-KYC",
  q=["how many reminders for kyc updation", "advance intimation for periodic updation", "kyc due notices to customers",
     "letters for re kyc", "what must bank do before kyc due date"],
  answer="""Before the due date the bank gives **at least three advance intimations**, including **at least one by letter**. After the due date it gives **at least three reminders**, again including **at least one by letter**, to customers who still haven't complied. Letters should carry easy instructions, an escalation route and the consequences of not updating, and each intimation/reminder must be **recorded in the system** for audit trail (Para 42(7)).""",
  refs=["Para 42(7)"]),

 dict(id="minor_major", title="Account opened as a minor: what happens when the customer turns major",
  q=["minor becomes major kyc", "what to do when minor account holder turns 18", "minor attains majority account",
     "fresh photograph when minor becomes major"],
  answer="""When a customer whose account was opened as a minor becomes a major, the bank must obtain **fresh photographs** and ensure that **CDD documents as per current standards** are available. Where required, the bank may carry out **fresh KYC** (Para 42(3)(v)).""",
  refs=["Para 42(3)"]),

 dict(id="small_account", title="Small Account: limits and conditions",
  q=["customer without address proof living in a slum", "no address proof open account", "homeless person bank account", "what is a small account", "small account limits", "can account be opened without documents", "customer has no ovd",
     "account for person without id proof", "small account balance limit", "small account withdrawal limit", "prisoner bank account",
     "how long is small account valid"],
  answer="""A **Small Account** lets an individual without an OVD open a savings account (Para 28). Limits:
- Total credits in a financial year: **₹1 lakh**
- Total withdrawals and transfers in a month: **₹10,000**
- Balance at any time: **₹50,000** (government grants, welfare benefits and procurement payments are not counted against the balance limit)

Conditions: a **self-attested photograph**; the designated officer certifies the signature or thumb impression made in their presence (for a **prisoner**, the jail officer-in-charge certifies). It is opened only at CBS-linked branches, **no foreign remittances** until full KYC, valid **12 months**, extendable by **12 more** if the holder shows they applied for an OVD.""",
  refs=["Para 28(1-3)", "Para 28(4)", "Para 5 – definition of ‘Small Account’"]),

 dict(id="otp_ekyc", title="Accounts opened with Aadhaar OTP e-KYC (non-face-to-face)",
  q=["aadhaar otp based ekyc account limits", "otp kyc account balance limit", "non face to face otp account conditions",
     "how long can otp ekyc account run", "loan through otp ekyc", "otp based e kyc rules"],
  answer="""Accounts opened by Aadhaar **OTP e-KYC in non-face-to-face mode** (Para 25):
- Customer gives specific consent; alerts/OTP go only to the **mobile registered with Aadhaar**.
- Aggregate balance across deposit accounts: **≤ ₹1 lakh**; credits in a financial year: **≤ ₹2 lakh**.
- Loans: **term loans only**, total **≤ ₹60,000 a year**.
- Full CDD (Para 23) or V-CIP must be done **within one year**; otherwise deposit accounts are **closed** and loan accounts get **no further debits**.
- The customer declares no other OTP-based non-face-to-face account exists with any other RE.""",
  refs=["Para 25(3-5)", "Para 25(6)"]),

 dict(id="vcip", title="Video KYC (V-CIP)",
  q=["what is video kyc", "what is v-cip", "can kyc be done on video call", "video based customer identification process",
     "v cip requirements", "video kyc rules", "where must video kyc recordings be stored"],
  answer="""**V-CIP** is a live, consent-based audio-visual interaction in which an authorised bank official identifies the customer with facial recognition and does CDD. If it meets the prescribed standards, it is treated **on par with face-to-face** identification (Para 5).

It can be used for onboarding individuals, proprietors, authorised signatories and beneficial owners, for converting OTP e-KYC accounts, and for re-KYC (Para 26). Key standards (Para 27): the infrastructure sits in the bank's own secured network; **end-to-end encryption**; connections from **IP addresses outside India blocked**; recordings carry **live GPS coordinates and date-time stamp**; liveness and face-match checks; accounts become operational only **after concurrent audit**; all data and recordings are **stored in India**.""",
  refs=["Para 5 – definition of ‘Video based Customer Identification Process (V-CIP)’", "Para 26"]),

 dict(id="digital_kyc", title="Digital KYC process",
  q=["what is digital kyc", "digital kyc process steps", "live photo kyc", "kyc through app at customer place"],
  answer="""In **digital KYC**, an authorised officer uses the bank's authenticated application to capture a **live photo** of the customer and the original OVD (or proof of possession of Aadhaar), with the **latitude and longitude** of the location (Para 5). The application must watermark the photo with the CAF number, GPS coordinates, the official's name and employee code, and the date and time stamp, and access must be controlled by login/OTP (Para 24).""",
  refs=["Para 5 – definition of ‘Digital KYC’", "Para 24(4)"]),

 dict(id="non_f2f_edd", title="Enhanced due diligence for non-face-to-face onboarding",
  q=["non face to face account opening conditions", "online account opening without visiting branch", "remote onboarding edd",
     "first transaction in non face to face account", "digilocker account opening rules", "risk category for online opened account"],
  answer="""For non-face-to-face onboarding (other than Aadhaar OTP accounts) the bank must (Para 44):
1. Offer **V-CIP as the first option** where available.
2. Allow transactions only from the **mobile number used at account opening**.
3. **Verify the current address by positive confirmation** before allowing operations.
4. Obtain and **verify PAN**.
5. Ensure the **first transaction is a credit from the customer's existing KYC-compliant bank account**.
6. Treat the customer as **high risk** with enhanced monitoring until identity is verified face-to-face or by V-CIP.""",
  refs=["Para 44", "Para 5 – definition of ‘Non-face-to-face customers’"]),

 dict(id="risk_categorisation", title="Risk categorisation of customers",
  q=["how are customers classified into risk categories", "classification of customers by risk", "can i tell a customer that he is high risk", "should customer be told his risk category", "disclose risk category to customer", "how are customers risk categorised", "low medium high risk customer", "basis of risk categorisation",
     "can we tell customer his risk category", "how often review risk category", "risk based approach kyc"],
  answer="""Customers are categorised as **low, medium or high risk** on parameters such as identity, social/financial status, nature and location of business, geography, products, delivery channel and types of transactions (Para 20). The risk category and its reasons are **confidential**; they must not be revealed to the customer, to avoid tipping off (Para 20(4)). The bank reviews risk categorisation **at least once every six months** (Para 41(1)).""",
  refs=["Para 20", "Para 41"]),

 dict(id="beneficial_owner", title="Beneficial owner thresholds",
  q=["beneficial owner company 10 percent", "10 percent shareholder beneficial owner", "who is a beneficial owner", "beneficial ownership threshold for company", "ubo identification", "beneficial owner of partnership",
     "beneficial owner trust", "controlling ownership interest percentage", "beneficial owner of society or association"],
  answer="""The **beneficial owner (BO)** is the natural person who ultimately owns or controls the customer (Para 5):

| Customer | BO is the natural person holding |
|---|---|
| Company | **more than 10%** of shares, capital or profits, or control by other means |
| Partnership firm | **more than 10%** of capital or profits, or control |
| Unincorporated association / body of individuals (incl. societies) | **more than 15%** of property, capital or profits |
| Trust | author, trustee, beneficiaries with **10% or more** interest, and anyone with ultimate effective control |

If no such person is found for a company, partnership or association, the **senior managing official** is treated as the BO. For entities **listed** on an Indian stock exchange (or their subsidiaries), shareholders/BOs need not be identified (Para 38).""",
  refs=["Para 5 – definition of ‘Beneficial Owner (BO)’", "Para 38"]),

 dict(id="proprietor", title="Account of a sole proprietary firm",
  q=["documents for proprietorship account", "how to open account of sole proprietor", "proof of business for proprietary concern",
     "proprietorship firm kyc", "shop owner current account documents", "udyam certificate for account opening"],
  answer="""The bank does the **CDD of the proprietor** (Para 30) and obtains **any two** proof-of-business documents in the firm's name (Para 31), such as:
- a registration certificate, including the **Udyam Registration Certificate**
- a Shop and Establishment certificate or licence
- sales and income tax returns
- a CST/VAT/**GST** certificate
- a certificate from the Sales Tax/Service Tax/Professional Tax authorities
- an IEC, or a professional body's licence or certificate of practice
- the complete **Income Tax Return** of the proprietor showing the firm's income
- **utility bills**

If two aren't possible, the bank may at its discretion accept **one**, with **contact point verification** of the business at the address (Para 32).""",
  refs=["Para 31", "Para 32", "Para 30"]),

 dict(id="company", title="Account of a company",
  q=["documents for company account opening", "kyc of private limited company", "corporate account documents", "company current account kyc"],
  answer="""For a **company** the bank obtains certified copies (or e-documents) of (Para 33):
1. The certificate of incorporation
2. The Memorandum and Articles of Association
3. The company's PAN
4. A **board resolution** and power of attorney to the persons transacting
5. KYC documents (as per Para 23) of the beneficial owner and the attorney holders
6. The names of the persons holding **senior management** positions
7. The registered office and principal place of business, if different""",
  refs=["Para 33"]),

 dict(id="partnership", title="Account of a partnership firm",
  q=["documents for partnership firm account", "kyc of partnership", "partnership deed account opening"],
  answer="""For a **partnership firm** (Para 34): the registration certificate, the **partnership deed**, the firm's PAN, KYC documents of the beneficial owner and attorney holders, the **names of all partners**, and the address of the registered office and principal place of business.""",
  refs=["Para 34"]),

 dict(id="trust", title="Account of a trust",
  q=["kyc documents for a trust account", "trust account documents required", "documents for trust account", "kyc of trust", "trust deed account opening"],
  answer="""For a **trust** (Para 35): the registration certificate, the **trust deed**, the PAN or Form 60 of the trust, KYC of the beneficial owner and attorney holders, the names of **beneficiaries, trustees, settlor, protector and authors**, the registered office address, and the **list of trustees** with KYC of those authorised to transact.""",
  refs=["Para 35"]),

 dict(id="pep", title="Politically Exposed Persons (PEPs)",
  q=["can we open an account of a politically exposed person", "open account for pep", "existing customer has become a minister", "can we open account of a politically exposed person", "pep account rules", "who is a pep", "account of a politician",
     "senior management approval for pep", "existing customer becomes pep", "relatives of pep"],
  answer="""A bank **may** open accounts for PEPs, but in addition to normal CDD it must (Para 45):
- have systems to identify whether a customer or BO is a PEP;
- take reasonable measures to establish the **source of funds/wealth**;
- obtain **senior management approval** to open the account (and to continue it if an existing customer **becomes** a PEP);
- keep all such accounts under **enhanced ongoing monitoring**.

This also applies to **family members and close associates** of PEPs. PEPs here are individuals entrusted with prominent public functions **by a foreign country**: heads of state or government, senior politicians, senior government, judicial or military officers, senior executives of state-owned corporations, and important political party officials.""",
  refs=["Para 45"]),

 dict(id="records", title="How long records must be kept",
  q=["how long should kyc records be preserved", "record retention period", "how many years keep transaction records",
     "preservation of account opening documents", "record keeping kyc"],
  answer="""Under Para 50:
- **Transaction records**: at least **5 years from the date of the transaction**.
- **Identification and address records** (from account opening and during the relationship): at least **5 years after the business relationship ends**.
- **Debit hold** information: 5 years from the date the hold was placed.

Records must let any individual transaction be **reconstructed** (nature, amount, currency, date, parties), may be kept in **hard or soft** form, and must be made available swiftly to competent authorities.""",
  refs=["Para 50"]),

 dict(id="ckycr", title="Central KYC Records Registry (CKYCR) and KYC Identifier",
  q=["role of cersai", "what does cersai do", "what is ckyc", "ckycr upload timeline", "kyc identifier", "how to use ckyc number to open account", "cersai kyc",
     "within how many days upload to ckycr"],
  answer="""**CERSAI** acts as the Central KYC Records Registry (Para 65(1)). The bank must **upload the customer's KYC records to CKYCR within 10 days** of starting an account-based relationship (Para 65(2)) and communicate the **KYC Identifier** to the customer once it is generated (Para 65(7)). A customer can give their KYC Identifier with **explicit consent** for the bank to download their records from CKYCR instead of submitting documents again (Para 23(4)).""",
  refs=["Para 65(2)", "Para 65(7)", "Para 5 – definition of ‘Central KYC Records Registry’", "Para 5 – definition of ‘Know Your Client (KYC) Identifier’"]),

 dict(id="walkin", title="Walk-in customers and the ₹50,000 threshold",
  q=["limit for walk in transactions without id", "walk in customer without id limit", "when is kyc needed for walk in customer", "walk in customer 50000", "identification for occasional transaction",
     "structuring transactions below 50000", "kyc for demand draft above 50000", "cash for demand draft"],
  answer="""Identification is required for a **walk-in customer** when a transaction is **₹50,000 or more** (single, or several that appear connected), and whenever the bank believes someone is **structuring** transactions below ₹50,000 (Para 21(5)–(6)). Remittances by DD, NEFT, IMPS, etc. and travellers' cheques of **₹50,000 and above** must be made by debit to the account or against cheques, **not against cash** (Para 75).""",
  refs=["Para 21", "Para 75", "Para 5 – definition of ‘Walk-in Customer’"]),

 dict(id="no_introduction", title="Introduction for account opening",
  q=["can staff ask for an introducer", "new customer in city introducer needed", "ask for introduction from existing customer", "is introduction required to open account", "does customer need an introducer", "introducer for savings account"],
  answer="""**No.** The bank must ensure that it **does not seek introductions** while opening accounts (Para 21(7)).""",
  refs=["Para 21"]),

 dict(id="joint_account", title="Joint accounts",
  q=["kyc for joint account", "do all joint holders need kyc", "joint account cdd"],
  answer="""The CDD procedure must be followed for **all the joint account holders** while opening a joint account (Para 17(7)).""",
  refs=["Para 17"]),

 dict(id="refuse_account", title="When the bank must not open an account",
  q=["customer refuses to give photograph", "customer refuses to give documents", "customer not giving details for kyc", "when can bank refuse to open account", "benami account", "anonymous account", "customer not cooperating with kyc",
     "can bank reject kyc application", "fictitious name account"],
  answer="""The bank must **not** open an account in an **anonymous, fictitious or benami** name, or where it cannot apply CDD because the customer doesn't cooperate or the documents are unreliable (it should consider filing an STR) (Para 17). At the same time, the policy must **not deny banking to the general public**, especially the financially or socially disadvantaged and Persons with Disabilities. An application can't be rejected **without application of mind**, and the officer must **record the reasons** (Para 18).""",
  refs=["Para 17", "Para 18"]),

 dict(id="tipping_off", title="Suspicion during KYC: tipping off",
  q=["what if we suspect money laundering while doing kyc", "suspect money laundering during account opening", "what to do if customer seems suspicious during kyc", "what if we suspect money laundering during kyc", "tipping off customer", "suspicious customer at account opening"],
  answer="""If the bank suspects money laundering or terrorist financing and believes that continuing CDD would **tip off** the customer, it should **not pursue CDD** and should instead **file an STR with FIU-IND** (Para 19).""",
  refs=["Para 19"]),

 dict(id="monitoring", title="Transactions that must be monitored",
  q=["which transactions to monitor", "ongoing due diligence", "unusual transactions monitoring", "red flags in account",
     "multi level marketing accounts", "can ai be used for transaction monitoring"],
  answer="""Banks must necessarily monitor (Para 40): **large and complex** transactions (including RTGS) with no apparent economic rationale; transactions above thresholds for the account category; **high turnover** inconsistent with the balance; and **third-party cheques/drafts followed by large cash withdrawals**. Monitoring is aligned to risk, with **MLM company** accounts watched closely (Para 41). Banks may use **AI and ML** to support monitoring (Para 40).""",
  refs=["Para 40", "Para 41"]),

 dict(id="mule_debit_hold", title="Money mule accounts and debit hold (SOP)",
  q=["why is my account frozen", "account frozen without notice", "bank froze my account", "how can a bank catch money mules", "how to detect mule accounts", "what is a money mule account", "debit hold on suspicious account", "how long can debit hold continue",
     "highly suspicious account sop", "customer complaint about debit hold", "mule account rules"],
  answer="""A **money mule account** is one used on behalf of another person, knowingly or unknowingly, to receive, layer or transfer proceeds of crime, fraud or terrorist financing (Para 5). Under the SOP for highly suspicious transactions/accounts (Para 68):
- The bank may place a **debit hold**, with higher-level approval and no mechanical account-level holds.
- It notifies the customer **promptly** (or by end of the next working day), who has **7 calendar days** to explain.
- The bank decides within **7 days** of the explanation: remove the hold, or continue it and report to the **jurisdictional police**.
- If no direction to continue comes from the police or another competent authority within **30 days**, the hold is removed on the **31st day**, provided the bank is satisfied with its EDD.
- Complaints go to Nodal Officers and are resolved within **30 days**.""",
  refs=["Para 68(2-4)", "Para 68(8)", "Para 5 – definition of ‘Money Mule Account’", "Para 5 – definition of ‘Highly Suspicious account’", "Para 5 – definition of ‘Debit Hold’"]),

 dict(id="str_ctr", title="Reporting to FIU-IND (STR / CTR)",
  q=["what is str", "suspicious transaction report", "cash transaction report", "reporting to fiu ind", "who files str",
     "penalty for delay in reporting to fiu"],
  answer="""Banks furnish information to the **Director, FIU-IND** under the PML Rules (Para 52), using FIU-IND's formats and utilities for **Cash Transaction Reports (CTR)** and **Suspicious Transaction Reports (STR)** (Para 53). **Each day of delay** in reporting, or in rectifying a mis-represented transaction, counts as a separate violation (Para 54). Banks need **robust software** that raises alerts when transactions don't fit the customer's profile (Para 55). The **Principal Officer** is responsible for reporting (Para 15).""",
  refs=["Para 53", "Para 54"]),

 dict(id="officers", title="Designated Director and Principal Officer",
  q=["who is responsible for kyc compliance in a bank", "who ensures kyc compliance", "who is designated director", "who is principal officer", "can principal officer be designated director"],
  answer="""The **Designated Director** is a Board-nominated person responsible for overall compliance with the PML Act obligations (Para 14). The **Principal Officer** ensures compliance, monitors transactions and shares/reports information (Para 15). The bank must **not nominate the Principal Officer as the Designated Director**, and both names go to FIU-IND and RBI.""",
  refs=["Para 14", "Para 15"]),

 dict(id="sanctions", title="Sanctions lists (UAPA / UNSC)",
  q=["sanctions screening kyc", "unsc list customer", "terrorist list account", "uapa obligations bank", "freeze account of designated person"],
  answer="""Banks must ensure they hold **no account** in the name of individuals/entities on the **UNSC sanctions lists** (the ISIL (Da'esh) & Al-Qaida list and the Taliban list) under section 51A of the UAPA (Para 56), screen customers against these lists at onboarding (Para 17(9)), and follow the WMD Act obligations and the daily check of the **UNSCR 1718 list** (Paras 57–58).""",
  refs=["Para 56", "Para 58"]),

 dict(id="nri_certification", title="NRI / PIO customers: who can certify documents",
  q=["nri account kyc certified copy", "who can certify documents for nri", "pio kyc documents", "notary abroad kyc"],
  answer="""For **NRIs, PIOs and FPIs**, besides the bank's own comparison with the original, the bank may accept an original certified copy certified by: authorised officials of overseas branches of Indian scheduled commercial banks, branches of overseas banks with which Indian banks have relationships, a **Notary Public abroad**, a Court Magistrate, a Judge, or the **Indian Embassy/Consulate** in the customer's country of residence (Para 5, Certified Copy).""",
  refs=["Para 5 – definition of ‘Certified Copy’"]),

 dict(id="foreign_student", title="Accounts of foreign students",
  q=["foreign student bank account", "nro account for foreign student", "student from abroad account documents"],
  answer="""A bank may open an **NRO account** for a foreign student on the basis of the **passport** (with visa and immigration endorsement), a photograph and the **admission letter** from the Indian institution. The local address must be declared and verified within **30 days**; until then, foreign remittances are capped at **USD 1,000** and withdrawals at **₹50,000** in total. Students of **Pakistani nationality** need RBI's prior approval (Para 48).""",
  refs=["Para 48"]),

 dict(id="shg", title="Self Help Group (SHG) accounts",
  q=["kyc for self help group", "shg savings account kyc", "do all shg members need kyc"],
  answer="""CDD of **all members is not required** to open an SHG's savings account; CDD of **all office bearers** is enough. CDD of all members may be done at the time of **credit linking** (Para 47).""",
  refs=["Para 47"]),

 dict(id="branch_transfer", title="Transfer of account to another branch",
  q=["kyc on transfer of account to another branch", "fresh kyc when shifting branch", "account transfer kyc"],
  answer="""KYC done by one branch is **valid for transfer to any other branch of the same bank**, provided full KYC was completed and it is **not due for periodic updation** (Para 29).""",
  refs=["Para 29"]),

 dict(id="ucic", title="Unique Customer Identification Code (UCIC)",
  q=["what is ucic", "unique customer identification code", "fresh kyc for second account same bank"],
  answer="""The bank allots a **UCIC** to new and existing individual customers (Para 70). CDD is applied at the **UCIC level**, so an existing KYC-compliant customer opening another account or taking another product **does not need a fresh CDD** for identification (Para 17(6)).""",
  refs=["Para 70", "Para 17"]),

 dict(id="third_party_cdd", title="Relying on CDD done by a third party",
  q=["can bank rely on kyc done by another bank", "third party kyc reliance", "use kyc of another institution"],
  answer="""A bank **may rely on CDD done by a third party**, if it gets the records immediately (from the third party or CKYCR), is satisfied that copies will be available without delay, the third party is **regulated** and follows PML-Act-compliant CDD, and is **not based in a high-risk jurisdiction**. The bank still bears the **ultimate responsibility** for CDD (Para 22).""",
  refs=["Para 22"]),

 dict(id="secrecy", title="Secrecy of customer information",
  q=["share customer kyc with insurance company", "give customer details to insurance company to sell policy", "can kyc data be shared with third party for sales", "can kyc information be used for cross selling", "customer data confidentiality", "sharing customer information",
     "when can bank disclose customer information"],
  answer="""Customer information collected for opening an account is **confidential** and must not be used for **cross-selling** or any other purpose without the customer's **express permission**. Disclosure is allowed only under compulsion of law, a duty to the public, the bank's own interest, or with the customer's consent (Para 63).""",
  refs=["Para 63"]),

 dict(id="cheque_validity", title="Validity period of cheques and drafts",
  q=["cheque dated four months ago", "can a 4 month old cheque be honoured", "cheque older than 3 months", "validity of cheque", "cheque older than three months", "stale cheque payment", "draft validity period"],
  answer="""The bank must **not pay** cheques, drafts, pay orders or banker's cheques presented **beyond three months** from the date of the instrument (Para 67).""",
  refs=["Para 67"]),

 dict(id="customer_update_30days", title="Customer's duty to update changed documents",
  q=["customer changed address must inform bank", "within how many days customer should update documents"],
  answer="""Customers must submit any **update to their documents within 30 days** of the update, so the bank can update its records (Para 42(6)).""",
  refs=["Para 42(6)"]),

 dict(id="training", title="Employee training and hiring under KYC norms",
  q=["kyc training for staff", "employee training kyc", "know your employee", "front desk staff training kyc"],
  answer="""Banks must have a **Know Your Employee** screening policy in hiring, and an **ongoing training programme** on KYC/AML/CFT. The focus differs for **frontline staff, compliance staff and staff dealing with new customers**, and front-desk staff are specially trained to handle issues arising from lack of customer education (Para 79). *That is exactly what this desk is for.*""",
  refs=["Para 79"]),

 dict(id="wire_transfer", title="Information that must travel with a wire transfer",
  q=["what information must accompany a wire transfer", "cross border wire transfer originator information", "wire transfer rules kyc",
     "beneficiary information in wire transfer", "domestic wire transfer 50000 non account holder"],
  answer="""Every **cross-border wire transfer** must carry accurate, complete and meaningful **originator and beneficiary information**: the originator's name, account number (or a unique transaction reference), and address or national identity number or customer ID or date and place of birth; and the beneficiary's name and account number. **Domestic** wire transfers carry the same information where the originator is an account holder, or where a non-account holder sends **₹50,000 or more**. The ordering bank must **not execute** a transfer it cannot comply for, and must identify anyone **structuring** transfers below ₹50,000 (Para 74).""",
  refs=["Para 74"]),


 dict(id="minor_open", title="Accounts of minors",
  q=["can a minor open a bank account", "can a 16 year old open a savings account", "kyc of a minor", "minor account opening rules",
     "child bank account kyc", "can a 10 year old operate account"],
  answer="""Whether a minor may open or operate an account independently is decided by RBI's instructions on **deposit accounts of minors** and the bank's own policy, **not by this KYC Direction**. For KYC, the minor is a customer like any other individual, and the CDD of Para 23 applies.

What this Direction does say about minors: when a customer whose account was opened as a minor **becomes a major**, the bank obtains **fresh photographs** and makes sure CDD documents meet current standards, doing fresh KYC where required (Para 42(3)(v)).""",
  refs=["Para 42(3)"]),

 dict(id="e_document", title="DigiLocker documents and equivalent e-documents",
  q=["can a bank accept a digilocker copy of a driving licence", "is digilocker document valid for kyc", "equivalent e-document meaning",
     "e document for kyc", "digitally signed document kyc"],
  answer="""Yes. An **equivalent e-document** is the electronic version of a document issued by the issuing authority **with its valid digital signature**, including documents in the customer's **DigiLocker** account (Para 5). When a customer submits one, the bank must **verify the digital signature** under the IT Act and take a **live photo** of the customer (Para 23, proviso (iii)). Onboarding this way without meeting the customer counts as **non-face-to-face** and attracts the enhanced due diligence in Para 44.""",
  refs=["Para 5 – definition of ‘Equivalent e-document’", "Para 23(6)"]),

 dict(id="infirm", title="Old, ill or infirm customers who can't complete normal KYC",
  q=["can an elderly bedridden customer get kyc exemption", "old age customer cannot do biometric", "kyc for sick customer",
     "customer unable to give pan due to illness", "e kyc fails due to old age", "infirm customer kyc relaxation"],
  answer="""The Direction has two specific reliefs:
- **Benefit/subsidy customers**: if Aadhaar e-KYC authentication can't be done because of **injury, illness or infirmity of old age**, the bank still takes the Aadhaar number and identifies the customer, preferably by **offline verification** or else by a **certified copy of another OVD**. A bank official must do this CDD, and the case is recorded in a **centralised exception database** subject to audit (Para 23, proviso).
- **PAN/Form 60**: banks must build into their policy **relaxations for continued operation** of accounts of customers who can't provide PAN or Form 60 for the same reasons, with enhanced monitoring (Para 43).

There is no blanket exemption from KYC.""",
  refs=["Para 23(6)", "Para 43"]),

 dict(id="huf", title="KYC of a Hindu Undivided Family (HUF)",
  q=["what is the kyc for an huf", "huf account documents", "hindu undivided family account kyc"],
  answer="""The Direction includes a **Hindu undivided family** in its definition of a **'person'** (Para 5), so an HUF is a customer to whom KYC applies. Unlike companies, firms and trusts, though, the Direction **does not give a separate document list for HUFs**. The bank applies its Board-approved KYC policy, which normally includes CDD of the individuals who operate the account. Please follow your bank's policy for the exact HUF documents.""",
  refs=["Para 5 – definition of ‘Person’"]),

 dict(id="bc_ekyc", title="Biometric e-KYC by business correspondents",
  q=["can a business correspondent do biometric e-kyc", "bc agent ekyc", "aadhaar face authentication bank", "who can do biometric e kyc"],
  answer="""Yes. **A bank official, a business correspondent or a business facilitator** can perform **biometric-based e-KYC authentication, including Aadhaar Face Authentication** (Para 23, Explanation 2). BCs can also collect re-KYC self-declarations after biometric e-KYC, while the bank keeps the ultimate responsibility (Para 42(3)(iv)).""",
  refs=["Para 23, Explanation 2", "Para 42(3)"]),

 dict(id="kyc_policy", title="The bank's KYC policy",
  q=["what is kyc policy and who approves it", "who approves the kyc policy", "elements of kyc policy", "what must a kyc policy contain"],
  answer="""Every bank must have a **KYC policy approved by its Board** (or a Board committee with delegated power). It has four key elements: **Customer Acceptance Policy, Risk Management, Customer Identification Procedures and Monitoring of Transactions**. It must also cover periodic updation, any exceptional re-KYC measures, OVD for change of address, and re-KYC at any branch (Para 6).""",
  refs=["Para 6"]),

 dict(id="risk_assessment", title="The bank's ML/TF risk assessment",
  q=["how often must the bank do its ml tf risk assessment", "money laundering risk assessment periodicity",
     "enterprise wide risk assessment aml", "who sees the ml tf risk assessment"],
  answer="""Each bank carries out a documented **Money Laundering and Terrorist Financing Risk Assessment** covering clients, geographies, products, services, transactions and delivery channels. The Board (or its committee) sets the periodicity, but it must be **reviewed at least annually**, and the outcome goes to the Board and is made available to competent authorities (Para 10).""",
  refs=["Para 10"]),


 dict(id="overview", title="The KYC Directions in one page",
  q=["summary of this circular", "give me the summary", "summarise the kyc direction", "explain everything in the circular", "overview of kyc directions", "main points of the kyc circular",
     "what does this circular cover", "summary of kyc master direction"],
  answer="""The Directions run to 11 chapters. In one page:
1. **Preliminary** – applies to commercial banks (not SFBs, Payment Banks, LABs), with definitions (Paras 1–5)
2. **General** – Board-approved KYC policy, ML/TF risk assessment, Designated Director and Principal Officer (Paras 6–15)
3. **Customer Acceptance Policy** – no anonymous or benami accounts, no denial to the disadvantaged (Paras 16–19)
4. **Risk Management** – low, medium and high risk categories, kept confidential (Para 20)
5. **Customer Identification** – when to identify; reliance on third parties (Paras 21–22)
6. **Customer Due Diligence** – individuals, digital KYC, OTP e-KYC, V-CIP, small accounts, firms, companies, trusts, beneficial owners, ongoing monitoring, re-KYC, EDD (PEPs, non-face-to-face) and SDD (SHGs, foreign students, FPIs) (Paras 23–49)
7. **Record Management** – 5-year retention (Paras 50–51)
8. **Reporting to FIU-IND** – CTR and STR (Paras 52–55)
9. **International obligations** – UNSC sanctions, UAPA, WMD Act, FATF (Paras 56–64)
10. **Other instructions** – CKYCR, FATCA/CRS, mule-account SOP and debit hold, UCIC, wire transfers, DDs ≥ ₹50,000, PAN, staff training (Paras 65–79)
11. **Repeal** of earlier KYC instructions (Paras 80–83)

Ask me about any of these and I'll show you the paragraph.""",
  refs=["Para 1"]),

 dict(id="cdd_edd_sdd", title="CDD, EDD and SDD: the difference",
  q=["difference between cdd and edd", "what is enhanced due diligence", "what is simplified due diligence", "is edd required for high risk customers",
     "when is edd applied", "cdd vs edd vs sdd", "where is simplified kyc allowed"],
  answer="""- **CDD (Customer Due Diligence)** is the standard: identify and verify the customer and beneficial owner, and understand the purpose of the relationship (Para 5). It applies to every customer.
- **EDD (Enhanced Due Diligence)** adds extra steps where risk is higher: **non-face-to-face onboarding** (Para 44), **PEPs** (Para 45), client accounts opened by **professional intermediaries** (Para 46), debit-hold cases reported to police (Para 68), and generally **high-risk** customers, whose accounts get more intensive monitoring (Para 41).
- **SDD (Simplified Due Diligence)** eases the process in defined cases: **Self Help Groups** (CDD of office bearers only, Para 47), **foreign students** (Para 48) and eligible **Foreign Portfolio Investors** (Para 49).""",
  refs=["Para 5 – definition of ‘Customer Due Diligence (CDD)’", "Para 41"]),

 dict(id="pwd", title="Persons with disabilities and inclusive KYC",
  q=["can a visually impaired person open an account", "kyc for disabled customer", "blind person bank account", "person with disability kyc",
     "can a bank refuse a disabled customer", "special needs customer video kyc"],
  answer="""The Customer Acceptance Policy **must not deny banking** to the general public, especially the financially or socially disadvantaged, **including Persons with Disabilities (PwDs)**. An application can't be rejected without application of mind, and reasons must be recorded (Para 18). In **video KYC**, the liveness check **must not exclude persons with special needs**, and facial gestures like blinking aren't mandatory (Para 27).""",
  refs=["Para 18", "Para 27(2)"]),

 dict(id="penalty", title="Penalty for not following KYC",
  q=["what is the penalty for not doing kyc", "punishment for kyc violation", "fine for kyc non compliance", "consequence of kyc lapses for bank"],
  answer="""This Direction **does not set out penalty amounts**. It is issued under the anti-money laundering framework of the **PML Act, 2002 and PML Rules, 2005**, and lapses can attract enforcement action by the regulators under the applicable laws. One consequence is spelt out: when reporting to FIU-IND, **each day of delay** in reporting a transaction, or in rectifying a misrepresented one, counts as a **separate violation** (Para 54).""",
  refs=["Para 54"]),

 dict(id="rekyc_consequence", title="What happens if a customer doesn't complete re-KYC",
  q=["can a bank close my account if i don't update kyc", "what happens if kyc is not updated", "account blocked for kyc not updated",
     "consequence of not doing re kyc", "kyc pending account frozen"],
  answer="""The Direction **doesn't order closure** for a missed re-KYC. It requires the bank to send **three advance intimations and three reminders**, at least one of each by letter, explaining the steps and the **consequences under the bank's policy** (Para 42(7)). For **low-risk individuals**, the bank must keep allowing all transactions and complete the updation within **one year of the due date or by June 30, 2026, whichever is later** (Para 42(2)).

Separately, if an existing customer doesn't give **PAN or Form 60** by the notified date, operations are **temporarily ceased**, after notice and a hearing (Para 43).""",
  refs=["Para 42(7)", "Para 42(2)"]),

 dict(id="fatca", title="FATCA and CRS reporting",
  q=["fatca reporting bank", "what is crs", "form 61b", "fatca crs obligations"],
  answer="""Under **FATCA and CRS**, the bank follows Income Tax Rules 114F–114H. If it is a Reporting Financial Institution, it registers on the Income Tax e-filing portal and files **Form 61B** (or a NIL report) using the **Designated Director's** digital signature (Para 66).""",
  refs=["Para 66"]),

 dict(id="applicability", title="What this Direction is and who it applies to",
  q=["does this apply to small finance banks", "does kyc direction apply to payment banks", "is this applicable to cooperative banks", "does this apply to nbfcs", "does it apply to overseas branches", "is kyc needed to open an account in switzerland", "what is this circular about", "which circular is this", "who does this direction apply to", "when did kyc directions 2025 come into force",
     "is master direction 2016 still valid", "kyc master direction 2016 repealed"],
  answer="""This desk answers from the **Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025** (RBI/DOR/2025-26/169, dated November 28, 2025, updated as on November 27, 2026). It applies to **commercial banks** (banking companies, corresponding new banks and SBI), but **not to Small Finance Banks, Payment Banks or Local Area Banks**, which have their own directions (Para 3). It also applies to Indian banks' branches and majority-owned subsidiaries abroad to the extent local laws allow; where standards differ, the **more stringent** one applies (Para 4). It came into effect when placed on the RBI website, and it **repealed the earlier KYC instructions** for commercial banks, including the 2016 Master Direction (Paras 2, 80).""",
  refs=["Para 3", "Para 80"]),
]
