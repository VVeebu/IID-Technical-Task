"""This is for generating mock sign-up data for testing the pipeline. It is not used in production.
The data format is based on the EXPA GraphQL API, but the data itself is fictional and does not represent real people. 'interest_text' is solely added for this use case scenario.
"""
import csv

from config import SIGNUPS_CSV

FIELDS = ["signup_id", "first_name", "last_name", "email", "phone",
          "home_lc", "signup_date", "interest_text"]

_ROWS = [
    # id, first, last, phone, home_lc, date, interest_text
    (10001, "Andi", "Pratama", "081234567801", "AIESEC in Universitas Indonesia", "2026-11-20",
     "I want to lead a team and gain real leadership experience while working abroad."),
    (10002, "Siti", "Rahmawati", "+6281234567802", "AIESEC in Bandung", "2026-11-20",
     "Saya tertarik belajar pemrograman dan membangun aplikasi web di startup luar negeri."),
    (10003, "Budi", "Santoso", "085234567803", "AIESEC in Surabaya", "2026-11-20",
     "Ingin menjadi pemimpin yang lebih baik dan belajar mengelola organisasi."),
    (10004, "Dewi", "Lestari", "081334567804", "AIESEC in Yogyakarta", "2026-11-21",
     "I love data analysis and machine learning, and I want a software engineering internship."),
    (10005, "Rizky", "Ramadhan", "081234567805", "AIESEC in Jakarta", "2026-11-21",
     "I'd like to manage projects and inspire a team of volunteers."),
    (10006, "Putri", "Anggraini", "087734567806", "AIESEC in Malang", "2026-11-21",
     "Saya ingin belajar coding dan mengembangkan kemampuan di bidang teknologi."),
    (10007, "Fajar", "Nugroho", "+6282134567807", "AIESEC in Semarang", "2026-11-22",
     "Pengen ikut proyek kepemimpinan dan organisasi supaya lebih percaya diri memimpin tim."),
    (10008, "Maya", "Kusuma", "081934567808", "AIESEC in Bali", "2026-11-22",
     "I'm a computer science student interested in AI, cybersecurity, and software development."),
    (10009, "Clara", "Wijaya", "0812-ABC-9999", "AIESEC in Medan", "2026-11-22",   # malformed phone
     "I want to develop my leadership and run community events."),
    (10010, "Hendra", "Gunawan", "083834567810", "AIESEC in Makassar", "2026-11-22",
     "Saya suka teknologi dan ingin jadi developer atau data engineer."),
    (10011, "Aulia", "Fitri", "+6281534567811", "AIESEC in Padang", "2026-11-23",
     "Ingin mengasah kemampuan memimpin dan bekerja dalam tim internasional."),
    (10012, "Dimas", "Saputra", "081634567812", "AIESEC in Bogor", "2026-11-23",
     "I want to build apps and learn cloud computing and DevOps abroad."),
    (10013, "Nadia", "Permata", "085734567813", "AIESEC in Universitas Gadjah Mada", "2026-11-23",
     "To become a confident leader and manage cross-cultural teams."),
    (10014, "Yoga", "Aditya", "081834567814", "AIESEC in Palembang", "2026-11-24",
     "Saya tertarik dengan IT, jaringan komputer, dan pengembangan software."),
    (10015, "Intan", "Maharani", "+6285234567815", "AIESEC in Depok", "2026-11-24",
     "I'm passionate about organizing events and leading student communities."),
    (10016, "Galih", "Prasetyo", "082234567816", "AIESEC in Solo", "2026-11-24",
     "Pengen belajar web development, UI/UX, dan pemrograman Python."),
    (10017, "Rina", "Susanti", "12345", "AIESEC in Lampung", "2026-11-24",          # malformed phone
     "Saya ingin belajar kepemimpinan dan manajemen tim."),
    (10018, "Bayu", "Wicaksono", "081334567818", "AIESEC in Jember", "2026-11-25",
     "I want to work as a software engineer and explore artificial intelligence."),
    (10019, "Lia", "Handayani", "+6287834567819", "AIESEC in Pekanbaru", "2026-11-25",
     "Ingin menjadi pemimpin muda yang berdampak dan memimpin proyek sosial."),
    (10020, "Eko", "Setiawan", "081234567820", "AIESEC in Jambi", "2026-11-25",
     "Saya mau belajar data science dan membuat aplikasi mobile."),
    (10021, "Sari", "Utami", "085634567821", "AIESEC in Denpasar", "2026-11-26",
     "I hope to improve my teamwork and leadership by managing a project abroad."),
    (10022, "Tegar", "Hidayat", "081434567822", "AIESEC in Balikpapan", "2026-11-26",
     "I like programming, robotics, and cybersecurity and want a tech internship."),
    (10023, "Wulan", "Safitri", "+6281734567823", "AIESEC in Manado", "2026-11-26",
     "Saya ingin mengembangkan diri, memimpin tim, dan belajar organisasi internasional."),
]


def _to_dict(row) -> dict:
    n, first, last, phone, lc, date, text = row
    return {
        "signup_id": f"EXPA-{n}",
        "first_name": first,
        "last_name": last,
        "email": f"{first.lower()}.{last.lower()}@example.com",
        "phone": phone,
        "home_lc": lc,
        "signup_date": date,
        "interest_text": text,
    }


def build_rows() -> list[dict]:
    rows = [_to_dict(r) for r in _ROWS]
    by_id = {r["signup_id"]: r for r in rows}
    # 2 duplicate sign-up rows (same primary key appears again later in the feed)
    rows.insert(8, dict(by_id["EXPA-10005"]))
    rows.insert(20, dict(by_id["EXPA-10012"]))
    return rows


def write_signups_csv() -> None:
    with open(SIGNUPS_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(build_rows())


def fetch_new_signups() -> list[dict]:
    """Return new sign-ups. Mock: read signups.csv. Real: query EXPA GraphQL."""
    if not SIGNUPS_CSV.exists():
        write_signups_csv()
    with open(SIGNUPS_CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    write_signups_csv()
    print(f"Wrote {len(build_rows())} rows to {SIGNUPS_CSV.name}")
