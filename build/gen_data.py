#!/usr/bin/env python3
import json, re

colleges = json.load(open("/Users/abhishekgupta/abhishek-portfolio/build/colleges_data.json"))

def display(name):
    s = re.sub(r'\s*-\s*\[[^\]]*\]', '', name)
    s = re.sub(r'\[[^\]]*\]', '', s)
    s = re.sub(r'\s*-\s*Powered by Emversity', '', s, flags=re.I)
    s = re.sub(r'\s+', ' ', s).strip(' -')
    return s

clients360 = [
    {"name": "Affinity Education", "logo": "assets/logos/affinity.webp"},
    {"name": "CollegeHai", "logo": "assets/logos/collegehai.webp"},
    {"name": "Makunai Global", "logo": "assets/logos/makunai.webp"},
    {"name": "Maglo CRM", "logo": "assets/logos/maglo.webp"},
    {"name": "Babbler", "logo": "assets/logos/babbler.webp"},
    {"name": "Medway Next Pvt Ltd", "logo": "assets/logos/medway.webp"},
    {"name": "Ranch University", "logo": "assets/logos/clients/ranch.png"},
]

study = [
    ("Leverage Edu","leverageedu.com"),("SI-UK India","studyin-uk.com"),("Yocket","yocket.com"),
    ("Azent Overseas","azent.com"),("Edwise International","edwiseinternational.com"),
    ("KC Overseas","studies-overseas.com"),("GeeBee Education","geebeeworld.com"),
    ("Fateh Education","fateheducation.com"),("Transglobal Overseas","transglobaloverseas.com"),
    ("Leap Scholar","leapscholar.com"),("iSchoolConnect","ischoolconnect.com"),("Manya","manyagroup.com"),
    ("SIEC Education","siecindia.com"),("Karan Gupta Consulting","karangupta.com"),
    ("Aussizz Group","aussizzgroup.com"),("The Red Pen","theredpen.in"),("Canam Consultants","canamgroup.com"),
    ("Global Opportunities","global-opportunities.net"),("AECC Global","aeccglobal.in"),
    ("Education Vibes","educationvibes.in"),("MOKSH Overseas","moksh16.com"),("Rus Education","ruseducation.in"),
    ("MBBS Admission Abroad","mbbsadmissionabroad.in"),("Education Abroad","educationabroad.co.in"),
    ("Advent Education","adventeducation.com"),("Alwize Edu","alwizeedu.com"),
    ("Search Education","searcheducation.in"),("DREDU International","dreduinternational.in"),
    ("Edu-Mentor","edu-mentor.com"),("USWS Global","usworkstudy.in"),("Edvoy","edvoy.com"),
    ("ApplyBoard","applyboard.com"),("Meridean Overseas","meridean.org"),("Study Metro","studymetro.com"),
    ("Career Mosaic","careermosaicglobal.com"),("Study Smart","studysmart.co.in"),
    ("Inspirus Education","inspirus.com"),("GoStudy","gostudy.net"),("Career Gyan","careergyan.co"),
    ("Way2Overseas","way2overseas.com"),
]

def initials(name):
    parts = [p for p in re.sub(r'[^A-Za-z0-9 ]',' ',name).split() if p]
    skip = {"the","of","and","edu","group","india","overseas","global","education","consultants","consulting"}
    sig = [p for p in parts if p.lower() not in skip] or parts
    return ''.join(p[0] for p in sig[:2]).upper()

study_arr = [{"name": n, "domain": d, "abbr": initials(n)} for n, d in study]

college_arr = [{"name": display(c["name"]), "abbr": c["abbr"], "logo": ("assets/logos/colleges/"+c["logo"]) if c["logo"] else None} for c in colleges]

out = "window.PD=" + json.dumps({
    "clients": clients360,
    "study": study_arr,
    "colleges": college_arr,
}, ensure_ascii=False, separators=(',',':')) + ";"

open("/Users/abhishekgupta/abhishek-portfolio/data.js","w").write(out)
print("clients:",len(clients360),"study:",len(study_arr),"colleges:",len(college_arr),"with-logo:",sum(1 for c in college_arr if c["logo"]))
print("data.js bytes:", len(out))
