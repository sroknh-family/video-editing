# Sroknh Comedy Universe

Sroknh's content feels like **Cambodian youth culture**, not a rental advertisement.

## Brand philosophy

- Tell relatable, funny stories about university life, strict/loving Khmer parents, friendships, dating, money struggles, moving from the provinces to Phnom Penh, and Cambodian traditions.
- **Not every episode mentions renting or `sroknh.com`.** Most episodes are pure youth-culture comedy with only the small Sroknh logo; renting appears naturally only when the story calls for it (about 2 episodes per week).
- Long-term goal: young Cambodians see Sroknh as part of their everyday life, not just a site they open once a year when hunting for a room.

## Core recurring cast (`projects/_motion-template/puppet.js`)

| Character | Look ID | Personality | Default voice | Caption colour |
|---|---|---|---|---|
| **Dara (តារា)** | `dara` | Provincial university student trying to survive Phnom Penh. White student shirt, pocket pen, navy pants, red sneakers. | `funny-b` | `#ffe14d` (yellow) |
| **Meng (ម៉េង)** | `meng` | Overconfident friend with questionable advice ("It's close!" = 45 minutes away). Spiky hair, green bomber jacket, yellow sneakers. | `funny-a` | `#6ee7b7` (mint green) |
| **Nita (នីតា)** | `nita` | Clever female student who solves everyone's problems. Long hair, round glasses, indigo cardigan, neat skirt. | Narrator / short visual lines (no male voice-over on long lines) | `#c4b5fd` (lavender) |
| **ម៉ែ (Mom)** | `mae` | Loving but extremely investigative Khmer mother (packs 3 months of prahok, asks 7 questions in 5 seconds). Floral blouse, sampot, bun. | Narrator / short snappy cues | `#ff9fd0` (pink) |
| **ពូម្ចាស់ផ្ទះ (Landlord)** | `uncle` | Funny, traditional Cambodian landlord. Red-and-white krama, big belly, quirky rules. | `funny-a` | `#7ce8ff` (sky blue) |
| **Bro (ប្រូ)** | `bro` | Young employee who looks rich on Facebook/TikTok Stories (flashy dark streetwear + gold chain) but eats instant noodles on a plastic chair at home. | `funny-a` | `#ffb067` (Sroknh orange) |
| **Ly Chhenghour / "Thang Phu Hour" / Pu Hour (លី ឆេងហ៊ួរ / ថាងផូហ៊ួរ / ពូហ៊ួរ)** | `hour` | Ah Songha's tall best friend (yellow bucket hat, purple banana shirt, red crossbody bag). Tells everyone not to call him **លី ឆេងហ៊ួរ** (Ly Chhenghour) and insists on the cool alias **ថាងផូហ៊ួរ** (Thang Phu Hour) — which everyone mishears and shortens to **ពូហ៊ួរ** (Pu Hour / "Uncle Hour"), treating him like a polite elderly uncle. | `funny-a` | `#ffe14d` (yellow) |
| **Ah Leap Luk Lok Lak / "Bro V" (អាលាភលក់ឡុកឡាក់ / ប្រូ V)** | `leap` | Friend of Songha and Pu Hour who styles himself as TikTok's coolest Khmer Steav dancer ("Bro V") with bleached golden side-swept swoop bangs, black V streetwear top, red statement belt, ripped denim shorts, and flip-flops — while actually helping cook and sell sizzling Lok Lak street food at his family's night stall, turning wok-shaking into the viral Steav dance. | `dara` | `#ffe066` (gold) |
| **Phat Longheng / "Ah Long Heng-Soy" (ផាត់ ឡុងហេង / អាឡុងហេងស៊យ)** | `longheng` | Friend of Songha, Pu Hour, and Ah Leap (real team member Phat Longheng, used with his permission). Wears a red lucky-star headband, teal gold-dot camp shirt, navy shorts, and red sneakers. Swears his name *ហេង* ("lucky") guarantees smooth VIP trips, zero potholes, and free food — yet hits every bump and bill on the road. | `funny-a` | `#9cf2e6` (mint teal) |

Extra studio characters kept in `puppet.js` / 3D village cast: `songha` (Sroknh orange team member), `grandma` (elderly homeowner / យាយ), `teacher` (អ្នកគ្រូ), `mc` (festival announcer), `auntie`, `sophea`.

## Who lives where (the living world)

Stories must keep these facts. When a person is not in the story, the kit shows them in the background at this place and hour. Source: `projects/_story-kit/world.js`; change it there first.

| Person | Home | Work | Family | Day | Sunset | Night |
|---|---|---|---|---|---|---|
| `songha` | village_house | helps Sroknh, always on his phone | son of mae, grandson of grandma and grandpa | cafe_terrace | village | night_market |
| `mae` | village_house | cooks, sells noodles in the morning | mother of songha and kid | noodle_stall | village_house | village_house |
| `grandma` | village_house | grows flowers | mother of mae, wife of grandpa | village | village_house | village_house |
| `grandpa` | village_house | retired, drinks tea with everyone | husband of grandma | coffee_shop | big_tree | village_house |
| `kid` | village_house | pupil at the village school | little sister of songha | school | playground | village_house |
| `kidboy` | poor_house | pupil, collects cans after school | son of farmer and seller | school | football | poor_house |
| `farmer` | poor_house | grows rice | husband of seller, father of kidboy | rice_field | poor_house | poor_house |
| `seller` | poor_house | sells cakes at the market | wife of farmer, mother of kidboy | cake_stall | market_inside | night_market |
| `uncle` | middle_house | sells fruit, owns the rooms for rent | husband of auntie, father of lina | fruit_stall | rooms_for_rent | night_market_gate |
| `auntie` | middle_house | sells fish, knows all the news | wife of uncle, mother of lina | fish_stall | middle_house | middle_house |
| `lina` | middle_house | university student | daughter of uncle and auntie | university | riverside | night_market_food |
| `nita` | rooms_for_rent | university student, best marks | from the province, friend of lina | university_gate | book_shop | rooms_for_rent |
| `dara` | rooms_for_rent | new university student | from the province, his mother calls every day | university_steps | tea_shop | rooms_for_rent |
| `student` | rooms_for_rent | student, part-time at the tea shop | roommate of dara | university | tea_shop | street |
| `meng` | rooms_for_rent | says he has a business | friend of dara and bro | phone_shop | football | night_market_wheel |
| `bro` | rooms_for_rent | office worker who wants to look rich | friend of meng | clothes_shop | rich_gate | night_market_gate |
| `hour` | river_house | best friend of songha, always has an idea | lives with his uncle driver | pier | bridge | loklak_shop |
| `driver` | river_house | drives a tuktuk | uncle of hour | bus_station | petrol_station | street |
| `boss` | rich_house | owns the office and the mart | father of sophea | rich_steps | rich_house | rich_steps |
| `sophea` | rich_house | sells clothes online | daughter of boss, friend of lina | clothes_shop | cafe_terrace | rich_house |
| `guard` | village | guards the gate of the rich house | friend of driver | rich_gate | rich_gate | rich_gate |
| `teacher` | village | teaches at the village school | sister of doctor | school | book_shop | home |
| `doctor` | street | doctor | brother of teacher | hospital | pharmacy | hospital |
| `nurse` | street | nurse | cousin of barista | hospital | hospital | pharmacy |
| `barista` | rooms_for_rent | makes coffee in town | cousin of nurse | town_coffee | town_cafe | town_cafe |
| `waiter` | rooms_for_rent | serves noodles | works for chef | noodle_shop | noodle_shop | night_market_seafood |
| `chef` | street | owns the noodle shop | boss of waiter | noodle_shop | noodle_shop | night_market_grill |
| `mc` | street | speaks at weddings and festivals | old friend of uncle | wedding | wedding_stage | night_market_show |
| `leap` | village_house | helps cook and sell Lok Lak at night, dances like Bro V | friend of songha and hour | loklak_shop | barber | loklak_shop |
| `longheng` | village_house | drives the remork and swears he brings good luck | friend of songha, hour and leap | country_palms | country_pond | night_market_food |

## Reusable youth-culture props (`PROPS` in `puppet.js`)

- `suitcase`, `phone`, `noodles` (instant noodle cup + chopsticks), `coffee` (iced coffee), `book` (textbook), `riceBag` (provincial rice sack), `rooster`, `speaker`, `burst`, `note`.
