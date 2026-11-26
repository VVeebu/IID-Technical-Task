"""WhatsApp message drafting. This isn't used in a real case of using WhatsApp APis as that is too complex for this exercise. Instead, we just generate a message string to be sent to the user."""

_TEMPLATES = {
    "Leadership": (
        "Halo {first_name}! Terima kasih sudah mendaftar di AIESEC in Indonesia ({home_lc}). "
        "Kami lihat kamu tertarik mengembangkan jiwa kepemimpinan. Lewat AIESEC kamu bisa "
        "memimpin tim, menjalankan proyek nyata, dan belajar langsung dari pemimpin muda dunia. "
        "Boleh kami jadwalkan obrolan singkat 15 menit minggu ini?"
    ),
    "Technical": (
        "Halo {first_name}! Terima kasih sudah mendaftar di AIESEC in Indonesia ({home_lc}). "
        "Kami lihat kamu tertarik di bidang teknologi. Ada banyak peluang magang di bidang "
        "software, data, dan IT di berbagai negara. "
        "Boleh kami jadwalkan obrolan singkat 15 menit minggu ini untuk membahasnya?"
    ),
}


def draft_message(first_name: str, home_lc: str, category: str) -> str:
    if category not in _TEMPLATES:
        raise ValueError(f"no template for category {category!r}")
    return _TEMPLATES[category].format(first_name=first_name, home_lc=home_lc)
