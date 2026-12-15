
# COMELEC Antipas Chatbot - Messenger Webhook
# Deploy to Render.com (Free) - See README in comments
# Env vars needed: PAGE_ACCESS_TOKEN, VERIFY_TOKEN, PORT
import os, json, re, requests
from flask import Flask, request, jsonify

app = Flask(__name__)
PAGE_TOKEN = os.environ.get("PAGE_ACCESS_TOKEN", "")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "comelec-antipas-123")

MAIN_MENU = """Magandang araw! COMELEC - Office of the Election Officer, Antipas, Cotabato po.

Ano po ang kailangan ninyo? I-type lang ang NUMBER:

1 - NEW Registration
2 - TRANSFER
3 - REACTIVATION
4 - CORRECTION / Change of Name
5 - SCHEDULE / Saan Magparehistro
6 - STATUS ng Application
9 - Kausapin ang Staff

Halimbawa, i-type: 2 kung Transfer."""

def reply(text, sender):
    # Normalize
    t = text.lower().strip()
    # Remove punctuation for matching
    clean = re.sub(r'[^a-z0-9 ]', ' ', t)
    clean = re.sub(r'\s+', ' ', clean).strip()
    # Exact numbers first
    if clean in ("0","menu","main menu","balik","back"):
        return MAIN_MENU
    if clean in ("1","11","12","13","2","21","22","23","3","31","32","33","4","41","42","5","6","9"):
        return BY_CODE.get(clean, MAIN_MENU)
    # Natural language - Transfer 3 first (most specific)
    if any(k in clean for k in ["abroad","ofw","overseas","embassy","consulate","post to local","from post","foreign post","balikbayan"]):
        return BY_CODE["23"]
    if any(k in clean for k in ["kidapawan","matalam","mlang","makilala","magpet","president roxas","arakan","kabasalan","ibang bayan","ibang lungsod","ibang lugar","galing sa iba","lumipat ako galing","from other","other city","other municipality"]):
        return BY_CODE["22"]
    if any(k in clean for k in ["transfer","lipat","lumipat"]):
        # within Antipas cues
        if any(k in clean for k in ["barangay","poblacion","malatab","dito lang","same","within","antipas lang"]):
            return BY_CODE["21"]
        # default to transfer menu if ambiguous
        return BY_CODE["2"]
    if any(k in clean for k in ["barangay id","barangay cert","cedula","pnp clearance","company id","valid id","valid ids","ano id","anong id","requirements","requirement"]):
        return BY_CODE["13"]
    if any(k in clean for k in ["reactivat","deactivat","hindi nakaboto","hindi ako nakaboto","di nakaboto"]):
        return BY_CODE["3"]
    if any(k in clean for k in ["correct","mali","spelling","kasal","apelyido","change name","change of name","palitan"]):
        return BY_CODE["4"]
    if any(k in clean for k in ["schedule","saan","bukass","oras","kailan","where","when","magparehistro"]):
        return BY_CODE["5"]
    if any(k in clean for k in ["status","approved","na approve","naapprove","resulta"]):
        return BY_CODE["6"]
    if any(k in clean for k in ["new","bago","first time","firsttime","magparehistro","paano magpa","pwede ba"]):
        # if contains age/qualification
        if any(k in clean for k in ["edad","age","17","18","qualif"]):
            return BY_CODE["11"]
        return BY_CODE["1"]
    if any(k in clean for k in ["staff","tao","tawo","kausap","human","help","tulong"]):
        return BY_CODE["9"]
    if any(k in clean for k in ["hi","hello","hey","good morning","good afternoon","magandang"]):
        return MAIN_MENU
    # Fallback - ask clarification, never invent
    return """Hindi ko po masyadong naintindihan. Paki-type lang ang NUMBER para sigurado:

1 - NEW Registration
2 - TRANSFER (21=Within Antipas, 22=Galing ibang bayan, 23=Galing abroad)
3 - REACTIVATION
4 - CORRECTION
5 - SCHEDULE
6 - STATUS
9 - Kausapin ang Staff

Halimbawa: I-type 22 kung galing kayo sa ibang bayan."""

BY_CODE = {}
# Filled below after definitions to avoid forward ref in reply()
def _build():
    global BY_CODE
    BY_CODE = {
    "1": """NEW / FIRST-TIME REGISTRATION

I-type:
11 - Sino pwede magparehistro? (Qualifications)
12 - Ano requirements?
13 - Ano ang Valid IDs?
0 - Bumalik sa Main Menu""",
    "11": """SINO PWEDE MAGPAREHISTRO?

✅ Filipino citizen
✅ At least 18 years old sa araw ng halalan o isang araw bago ang May 2028 National Elections
✅ Resident ng Pilipinas ng at least 1 year
✅ Resident ng Antipas ng at least 6 months bago ang halalan
✅ Hindi disqualified by law

I-type 0 para bumalik sa Main Menu, 1 para bumalik sa NEW Menu.""",
    "12": """REQUIREMENTS FOR NEW:

1. Accomplished CEF-1 Form (Revised 2026) - makukuha sa opisina o sa comelec.gov.ph
2. 1 valid government-issued ID + photocopy - dalhin ang ORIGINAL for verification
3. Personal appearance - para sa biometrics: picture, fingerprints, at digital signature

HUWAG muna pirmahan / lagyan ng thumbmark ang Part 2 ng CEF-1. Gagawin po iyan sa harap ng Election Officer.

Pagkatapos mag-file, kunin at itago ang Acknowledgment Receipt.

I-type 0 para bumalik sa Main Menu, 1 para bumalik sa NEW Menu.""",
    "13": """TINATANGGAP NA VALID ID:
• PhilSys National ID / e-PhilID via eGovPH app
• Postal ID
• PWD ID
• Student ID / Library Card na pirmado ng school authority
• Senior Citizen ID
• LTO Driver's License / Student Permit
• NBI Clearance
• Philippine Passport
• SSS / GSIS / UMID ID
• IBP ID
• PRC License
• NCIP Certificate of Confirmation (ICCs/IPs)
• Iba pang valid government-issued ID

Dapat may: photo, full name, full address, at signature. Kung Passport lang, magdala ng supporting document na may complete address.

HINDI TINATANGGAP:
❌ Barangay ID / Barangay Certification
❌ Cedula
❌ PNP Clearance
❌ Company ID

I-type 0 para bumalik sa Main Menu.""",
    "2": """TRANSFER OF REGISTRATION RECORD

Alin po sa inyo? I-type:

21 - Transfer 1: Within Antipas lang (ibang barangay)
22 - Transfer 2: Galing sa ibang Bayan / Lungsod
23 - Transfer 3: Galing Abroad / Overseas Voter to Local
0 - Bumalik sa Main Menu""",
    "21": """TRANSFER 1 - WITHIN ANTIPAS

Halimbawa: Dati sa Poblacion, ngayon sa Malatab, pero Antipas pa rin.

Saan mag-file: OEO Antipas pa rin.

Dalhin:
1. CEF-1 - i-check: Transfer WITHIN the same City/Municipality/District
2. 1 valid ID + photocopy
3. Proof of new residence: Valid ID na may bagong address, utility bill, bank statement, o notarized Contract of Lease

Bakit kailangan pa? Kasi baka nagbago ang inyong barangay / precinct. Kailangan tugma ang record ninyo sa kung saan kayo boboto.

I-type 0 para bumalik sa Main Menu, 2 para bumalik sa TRANSFER Menu.""",
    "22": """TRANSFER 2 - FROM OTHER CITY / MUNICIPALITY

Halimbawa: Dati sa Kidapawan, Matalam, M'lang, o ibang bayan, ngayon sa Antipas na nakatira.

Saan mag-file: Sa OEO ng BAGONG tirahan - dito po sa OEO Antipas. Hindi na kailangan bumalik sa dati ninyong OEO.

Dalhin:
1. CEF-1 - i-check: Transfer FROM ANOTHER City/Municipality/District
2. 1 valid ID + photocopy
3. Proof of residence sa Antipas: Valid ID na may Antipas address, utility bill, bank statement, notarized Contract of Lease, o Barangay Certificate of Residency (pang-proof of residence lang, hindi valid ID)

Residency: Dapat at least 6 months na sa Antipas bago ang halalan.

Kami na po ang magko-coordinate sa dati ninyong OEO.

Kung deactivated din kayo, sabihin agad: Transfer with Reactivation.

I-type 0 para bumalik sa Main Menu, 2 para bumalik sa TRANSFER Menu.""",
    "23": """TRANSFER 3 - FROM POST TO LOCAL

Dati kayo Overseas Voter (bumoto sa Embassy / Consulate), ngayon bumalik na sa Pilipinas at sa Antipas na nakatira at boboto.

Saan mag-file: OEO Antipas.

Dalhin:
1. CEF-1 - i-check: Transfer FROM Foreign Post to Local OEO
2. Philippine Passport (pinaka-mainam) o 1 valid government-issued ID + photocopy
3. Proof of residence sa Antipas
4. Kung meron, dalhin ang dati ninyong Overseas Voting documents / OVF No. 1B - mag-message muna dito para ma-confirm kung kailangan.

Residency: At least 1 year sa Pilipinas at 6 months sa Antipas bago ang halalan.

Important: Pag na-transfer na kayo to Local, hindi na kayo Overseas Voter. Dito na kayo boboto sa Antipas.

I-type 0 para bumalik sa Main Menu, 2 para bumalik sa TRANSFER Menu.""",
    "3": """REACTIVATION

I-type:
31 - Bakit ako na-deactivate?
32 - Requirements for Reactivation
33 - Transfer with Reactivation
0 - Bumalik sa Main Menu""",
    "31": """BAKIT NA-DEACTIVATE?

Karaniwang dahilan:
• Hindi nakaboto sa 2 consecutive regular elections
• Naalis sa listahan dahil sa ground na itinakda ng batas

Hindi po ibig sabihin na burado na kayo forever. Pwede pa po ma-reactivate.

I-type 32 para sa requirements, 0 para bumalik sa Main Menu.""",
    "32": """REQUIREMENTS FOR REACTIVATION:

1. CEF-1 - i-check: Reactivation
2. 1 valid ID + photocopy
3. Personal appearance for biometrics

Kung may transfer o correction din, sabihin agad para maisama sa iisang application.

I-type 0 para bumalik sa Main Menu, 3 para bumalik sa REACTIVATION Menu.""",
    "33": """TRANSFER WITH REACTIVATION

Para po ito kung deactivated kayo AT lumipat din kayo ng tirahan.

Sabihin lang sa staff: Transfer with Reactivation para isang application lang.

Dalhin ang requirements ng Transfer (depende kung 21, 22, o 23) + valid ID.

I-type 21, 22, o 23 para makita ang requirements ng inyong Transfer type. I-type 0 para bumalik sa Main Menu.""",
    "4": """CORRECTION / CHANGE OF NAME / STATUS

I-type:
41 - Correction of Entries (maling spelling, birthdate, atbp.)
42 - Change of Last Name / Civil Status (dahil sa kasal)
0 - Bumalik sa Main Menu""",
    "41": """CORRECTION OF ENTRIES

Dalhin:
1. CEF-1 - i-check: Correction of Entries
2. 1 valid ID + photocopy
3. Supporting documents:
• Court Order o Order issued by Civil Registrar
• PSA-issued certificates na may correction / annotation
• Iba pang supporting evidence kung kinakailangan

Personal appearance pa rin po ay required.

I-type 0 para bumalik sa Main Menu, 4 para bumalik sa CORRECTION Menu.""",
    "42": """CHANGE OF LAST NAME / CIVIL STATUS

Dalhin:
1. CEF-1 - i-check: Change of Name
2. 1 valid ID + photocopy
3. Supporting documents:
• Certification from solemnizing officer
• Marriage Contract OR Court Order with Certificate of Finality
• Order issued by Civil Registrar / Consul General

I-type 0 para bumalik sa Main Menu, 4 para bumalik sa CORRECTION Menu.""",
    "5": """SCHEDULE & VENUE

Registration Period: Nov. 10, 2026 hanggang July 30, 2027 - para sa 2028 National and Local Elections.

Saan: Office of the Election Officer (OEO) - Antipas, Cotabato at sa mga satellite / mall / Register Anywhere Program (RAP) sites kapag may schedule.

Oras: 8:00 AM - 6:00 PM, Tuesday to Friday. Sa Saturdays at holidays na may scheduled registration: 8:00 AM - 5:00 PM.

Personal appearance po ay required. May priority lane para sa Senior Citizens, PWDs, at pregnant women.

I-type 0 para bumalik sa Main Menu.""",
    "6": """STATUS NG APPLICATION

Pagkatapos mag-file, may Acknowledgment Receipt kayo na may application number at ERB hearing date.

Paano mag-check: 5 days after ERB hearing date, magsadya / mag-message po sa OEO Antipas. Naka-post din sa opisina ang listahan ng approved registrants.

Paalala: Hindi pa po kayo registered voter pagka-file. Dadaan pa po sa Election Registration Board (ERB) hearing for approval. Ang receipt ay proof of filing lang, hindi guarantee ng approval.

Voter's ID: Ang PhilSys National ID po ang ginagamit ngayon. Walang bagong COMELEC Voter's ID na ini-issue sa registration na ito.

Para ma-check namin, i-type 9 at i-send ang: Buong Pangalan + Date ng pag-file. Huwag po mag-send ng ID number / birthdate dito sa chat.

I-type 0 para bumalik sa Main Menu.""",
    "9": """Naiintindihan po namin. Hindi po ito sakop ng auto-reply.

Mag-iwan po kayo ng:
1. Buong Pangalan
2. Concern (New / Transfer 1, 2, o 3 / Reactivation / Correction)
3. Contact Number

Sasagutin po kayo ng staff sa office hours. Salamat po sa pag-unawa. - COMELEC Antipas

I-type 0 para bumalik sa Main Menu.""",
    }
_build()

@app.route("/", methods=["GET"])
def home():
    return "COMELEC Antipas Chatbot is running. Use /webhook for Messenger.", 200

@app.route("/webhook", methods=["GET"])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Verification failed", 403

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(force=True, silent=True) or {}
    if data.get("object") == "page":
        for entry in data.get("entry", []):
            for ev in entry.get("messaging", []):
                sender = ev.get("sender", {}).get("id")
                msg = ev.get("message", {})
                text = msg.get("text", "")
                if sender and text:
                    ans = reply(text, sender)
                    send_message(sender, ans)
    return jsonify({"status":"ok"}), 200

def send_message(recipient, text):
    if not PAGE_TOKEN:
        print("No PAGE_TOKEN, would send:", text[:80])
        return
    url = f"https://graph.facebook.com/v21.0/me/messages?access_token={PAGE_TOKEN}"
    # Split long messages (Messenger limit 2000 chars)
    chunks = [text[i:i+1900] for i in range(0, len(text), 1900)] or [text]
    for ch in chunks:
        try:
            requests.post(url, json={"recipient":{"id":recipient},"message":{"text":ch}}, timeout=10)
        except Exception as e:
            print(e)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
