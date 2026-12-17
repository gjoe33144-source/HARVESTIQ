# HARVESTIQ
CONSOLIDATED CLIENT QUESTIONS
HarvestIQ Project
Consolidated Client Questions
Client: Bhavani Turmeric Traders
Project: Turmeric Trading Analytics -- Release 1.0
Document purpose: Requirements clarification before implementation


1. BRD -- Business Requirements Document
1. Does Agmarknet provide separate daily modal prices for finger and
   bulb turmeric? If not, should we continue using 88% of the finger
   price as the bulb benchmark?
2. How should transactions containing mixed finger and bulb turmeric be
   classified?
3. Can records labelled New and Old be mapped to specific crop
   years? If yes, what years should be assigned?
4. When curcumin values appear in both the CURCUMIN column and the
   REMARKS column, which value should take precedence?
5. Should average purchase and sale prices be calculated using
   quantity-weighted averages or simple arithmetic averages?
6. How should transactions be handled when the corresponding daily
   Erode market price is unavailable?
7. Is there any opening stock carried over from purchases made before
   December 2025 that should be included in the stock calculations?
8. How should partially paid transactions and outstanding payments be
   treated when calculating buyer payment delays?
9. Since polishing costs are not recorded by individual lot, how should
   the one-time polishing cost of ₹150 per quintal be allocated
   when calculating holding gains?
10. How should transactions be treated when the calculated holding
    period is zero because the purchase and sale occur within the same
    month?
11. How should stock shortages or sales exceeding available inventory be
    handled during FIFO allocation?



2. MONTHLY FILES -- December 2025 to November 2026
1. Can the transaction descriptions PUR, Purchase, and Kharid be
   standardized as Purchase, and Desp, SALE, and Sale as
   Sale?
2. Can the variety descriptions Viral, Fngr, and FINGER be
   standardized as Finger, while Root, Gatta, and Kizhangu
   are standardized as Bulb?
3. Can the grade descriptions P and Pol be standardized as
   Polished, while Raw, UP, and Unpol are standardized as
   Unpolished?
4. How should records with missing PARTY_CODE values be identified
   and linked to the appropriate farmers or buyers?
5. How should missing MARKET information be handled when identifying
   the source of purchases?
6. Do blank PAY_DATE values indicate outstanding payments, or are
   there other reasons for missing payment dates?
7. How should missing CROP_YEAR values be classified?
8. Are blank CURCUMIN values indicative of untested turmeric lots, or
   do they represent missing test results?
9. How should non-numeric curcumin descriptions such as "High" be
   interpreted?
10. How should repeated transaction numbers containing different
    transaction details be verified?
11. How should exact duplicate records and test transactions be
    distinguished and documented?
12. What explains discrepancies between recorded AMOUNT values and
    amounts calculated from standardized quantities and rates?
13. Are there any additional transaction types, variety descriptions,
    grade abbreviations, or measurement units that should be recognized?
14. How should transactions with incomplete or inconsistent information
    be classified when they cannot be reliably corrected?


3. REPORT FORMATS -- Existing Client Reports
1. Should the existing four turmeric classifications---Finger polished,
   Finger unpolished, Bulb polished, and Bulb unpolished---remain
   unchanged in the new reporting system?
2. Are the Bought and Sold columns intended to show quantities
   in quintals, transaction values, or both?
3. Should average buying and selling prices be calculated using
   quantity-weighted averages or simple averages?
4. Should Avg buy and Avg sell be expressed in rupees per
   quintal (₹/quintal)?
5. Should closing stock equal opening stock plus purchases minus sales,
   after accounting for any approved stock adjustments?
6. What should be displayed when there are no purchases or sales for a
   particular turmeric category during a month?
7. What information should be entered in the two additional blank rows
   in the existing report template?
8. Should the new report retain the Accounts and Partner
   approval/signature sections?
9. Should additional information such as old-crop stock, holding gains,
   storage costs, and outstanding payments be incorporated into the
   monthly report?
10. Should the existing report layout be retained, or can it be expanded
    to accommodate the additional analytical requirements in the BRD?
