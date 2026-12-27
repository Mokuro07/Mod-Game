# GUIDE TERJEMAHAN — PUBPET.SS (Yaku STEP 4)

## Kontrak output
- Tulis file output per chunk: `work/chunks/out_<chunk>.json`, format `{"strings":[{"id":"...","text":"..."}]}`.
- `id` PERSIS sama dengan field `id` item chunk (bukan `ids`).
- `text` = terjemahan Indonesia dari `masked`. TIDAK ADA placeholder di proyek ini.
- 1 string = 1 baris: JANGAN pernah menaruh newline di `text`.
- Tanda kutip di awal/akhir baris WAJIB dipertahankan persis: kalau `masked` mulai dengan `"` maka `text` juga mulai `"`; kalau berakhir `"` maka berakhir `"`.
- Jumlah simbol ♥ dan ❤ WAJIB sama dengan `masked` (posisinya boleh menyesuaikan kalimat).
- Simbol `…`, `~`, `!`, `?`, `—` dan kapitalisasi teriakan (HAAAH, NGAAAH) dipertahankan sesuai emosi.
- Jangan tambah spasi di awal/akhir teks.
- Kategori `dialog`/`narasi` bebas panjang (nggak ada batas UI di proyek ini).

## Gaya (WAJIB)
- Indonesia kasual non-baku, natural, kayak ngobrol: nggak/gak, aja, banget, kok, sih, deh, nih, kan, dong, ya. Hindari 'apakah/tidak/tersebut/merupakan'.
- Konten 18+ diterjemahkan jujur, ekspresif, luwes; jangan disensor, jangan eufemisme aneh, jangan istilah medis.
- Onomatopoeia (Haaah, Nngh, Mmmph, Hic, *slurp*, Chuuuck, Gluck, Smack) dipertahankan apa adanya, jangan diterjemahkan.
- Narasi (token bukan nama karakter, tanpa kutip) = sudut pandang orang pertama 'gue', mengalir kayak pikiran sendiri, kasar-santai.
- Dialog berkutip: ikuti persona pembicara (token di item: `me`=protagonis gue-lu, `alice`=aku-kamu polos-malu, `anto`=gue-lu tomboy-berisik-genit manggil 'Bos', `hetty`=aku-kamu dewasa-genit, dll).
- Nama karakter/tempat/merek & istilah keep JANGAN diterjemahkan walau di tengah kalimat.
- Jangan ubah makna, jangan nambah/kurangi kalimat.

## Istilah WAJIB diterjemahkan (glossary)
- tavern -> kedai
- tavern keeper -> pemilik kedai
- Magic Milk -> Susu Ajaib
- Lust Mark -> Tanda Birahi
- Demonbane Squad -> Pasukan Demonbane
- 114th Demonbane Squad -> Pasukan Demonbane ke-114
- Demon Lord -> Raja Iblis
- Captain -> Kapten
- Boss -> Bos
- Miss -> Nona
- adventurer -> petualang
- card game -> permainan kartu
- potion -> ramuan
- stamina potion -> ramuan stamina
- elixir -> eliksir
- aphrodisiac -> perangsang
- pheromone -> feromon
- pheromones -> feromon
- coin -> koin
- gold -> emas
- Claw-Tongued Frog -> Katak Lidah Cakar
- 51st floor -> lantai 51
- 108th floor -> lantai 108
- capital -> ibu kota
- goddess -> dewi
- blessing -> berkat
- curse -> kutukan
- love enchantment -> sihir cinta
- brothel -> rumah bordil
- drink -> minuman
- cock -> kontol
- dick -> kontol
- pussy -> memek
- cunt -> memek
- tits -> toket
- breast -> dada
- nipple -> puting
- nipples -> puting
- ass -> pantat
- butt -> pantat
- thighs -> paha
- womb -> rahim
- cervix -> serviks
- cum -> mani
- cumming -> muncrat
- semen -> mani
- to cum -> keluar
- gonna cum -> mau keluar
- about to cum -> hampir keluar
- cum inside -> keluar di dalam
- cum with me -> keluar bareng aku
- let's cum -> keluar bareng
- make me cum -> bikin aku keluar
- made me cum -> bikin aku keluar
- want to cum -> pengen keluar
- orgasm -> orgasme
- climax -> orgasme
- horny -> bernafsu
- aroused -> terangsang
- erection -> ereksi
- hard-on -> ngaceng
- love juice -> cairan birahi
- juices -> cairan
- lactation -> keluarnya ASI
- milk -> susu
- slut -> jalang
- bitch -> jalang
- whore -> sundal
- cum-bucket -> ember mani
- breeding sow -> induk babi
- lordling -> bangsawan kecil
- fuck -> ngentot
- fucking -> ngentot
- damn -> sial
- hell -> neraka
- bastard -> bangsat
- shit -> sialan
- brat -> bocah nakal
- panties -> celana dalam
- lingerie -> lingerie
- stockings -> stoking
- pet -> piaraan
- master -> tuan
- mistress -> nyonya

## Istilah WAJIB tetap Inggris (keep)
Alice, Anto, Hetty, Anton, Eirik, Eric, Thor, Sol, Chris, Hades, Andon, Doll, Doll3, MimicHades, Drunken Dog, Lord Anton, Demonbane, Lord, blackjack, poker, guild, rogue, dungeon, quest, slime, mimic, goblin, menu, creampie, blowjob, bra

## Persona karakter
- Protagonist: gue-lu | Narasi orang pertama: santai, kasar, blak-blakan, komedi; mantan petualang yang jadi pemilik kedai. Dialog: gue, nggak, aja, banget. Token: Me, me. Dipanggil 'Bos' sama Anto, 'Kapten' sama Alice. Nama asli Anton. Narasi non-dialog tetap pakai 'gue'. Jangan baku.
- Alice: aku-kamu | Sopan, polos, malu-malu, gampang gugup, sering ngulang kata ('A-aku...', 'Eh...'). Panggil protagonis 'Kapten'. Token: alice, Alice_*. Saat adegan mesra: malu tapi makin berani; tetap pakai 'aku-kamu'. Jangan kasar.
- Anto: gue-lu | Tomboy, berisik, suka minum & judi, ngegas, nantang, genit; manggil protagonis 'Bos'. Banyak 'nggak', 'dong', 'sih'. Token: anto, Anto_*. Nada berani dan cuek; umpatan wajar. Di adegan mesra tetap agresif-genit.
- Hetty: aku-kamu | Dewasa, tenang, genit, suka menggoda dengan nada santai dan percaya diri; bicara agak elegan tapi nyelekit. Token: hetty, Hetty_*. Wanita bersuami; panggil protagonis 'kamu' atau 'Bos' sesekali.
- Eirik: aku-kamu | Santai, sedikit culun, dramatis saat kalah judi. Token: Eirik, eirik (sekali tertulis 'Eric').
- Thor: aku-kamu | Pendek, tegas, gaya bandar/dealer kartu. Token: thor.
- Doll3: - | Robot/AI: kalimat pendek formal, nada datar, laporan sistem ('Peringatan! Modul mobilitas offline!'). Token: Doll3, doll3. Nama tetap Doll3.
- NPC_1: aku-kamu | Pelanggan kedai: kasar, mesum, suka menggoda; bahasa pasar. Token: NPC_1, npc_1, NPC_2-4, npc_2, Enemy_1/2, enemy. Varian kapital/kecil = tipe orang berbeda, pakai gaya pelanggan umum.
- XXX: aku-kamu | Misterius, dingin, tenang, mengancam halus; kalimat pendek. Token: XXX (pria berjubah).
- ShopManager: aku-kamu | Pedagang keliling: ramah berlebihan, culas, sok akrab ('Howdy' → 'Halo, penjelajah'). Token: ShopManager.
- Jeweler: aku-kamu | Tukang perhiasan: antusias, sopan, cepat. Token: Jeweler.
- godfather: aku-kamu | Pendeta/penghulu: formal, khidmat, kata-kata sakral. Token: godfather.
- husband: aku-kamu | Suami Hetty: santai, agak ketus, jutek. Token: husband.
- Andon: aku-kamu | Rekan guild: ramah, suka bergosip, nada kerja. Token: Andon.
- MimicHades: - | Suara monster/penanda khusus; kalau ada teks, nada mengancam. Token: MimicHades.
- Enemy: aku-kamu | Musuh/antagonis: sombong, mengancam, kasar. Token: Enemy_1, Enemy_2, enemy.

## Catatan
- Token `NEXT` / `BG` / `CG` / pose hanya penanda baris; abaikan, yang diterjemahkan cuma teksnya.
- Nama asset (E_Alice_*, E_Anto_*, E_Hetty_*) = rute cerita: Alice (polos, pelayan kedai), Anto (tomboy ekor binatang), Hetty (wanita bersuami).
