// WHO LIVES HERE. Every person has a home, work, family and a day. Stories must keep these facts.
// day, sunset, night = [place, what they do]. When a person is not in the story, they are seen there in the background.
export const LIVES = {
  songha:  { home: "village_house", work: "helps Sroknh, always on his phone", family: "son of mae, grandson of grandma and grandpa", day: ["cafe_terrace", "call"], sunset: ["village", "phone"], night: ["night_market", "eat"] },
  mae:     { home: "village_house", work: "cooks, sells noodles in the morning", family: "mother of songha and kid", day: ["noodle_stall", "cook"], sunset: ["village_house", "sweep"], night: ["village_house", "call"] },
  grandma: { home: "village_house", work: "grows flowers", family: "mother of mae, wife of grandpa", day: ["village", "flowers"], sunset: ["village_house", "rest"], night: ["village_house", "rest"] },
  grandpa: { home: "village_house", work: "retired, drinks tea with everyone", family: "husband of grandma", day: ["coffee_shop", "tea"], sunset: ["big_tree", "tea"], night: ["village_house", "rest"] },
  kid:     { home: "village_house", work: "pupil at the village school", family: "little sister of songha", day: ["school", "play"], sunset: ["playground", "play"], night: ["village_house", "play"] },
  kidboy:  { home: "poor_house", work: "pupil, collects cans after school", family: "son of farmer and seller", day: ["school", "play"], sunset: ["football", "play"], night: ["poor_house", "rest"] },
  farmer:  { home: "poor_house", work: "grows rice", family: "husband of seller, father of kidboy", day: ["rice_field", "farm"], sunset: ["poor_house", "carry"], night: ["poor_house", "rest"] },
  seller:  { home: "poor_house", work: "sells cakes at the market", family: "wife of farmer, mother of kidboy", day: ["cake_stall", "sell"], sunset: ["market_inside", "sweep"], night: ["night_market", "sell"] },
  uncle:   { home: "middle_house", work: "sells fruit, owns the rooms for rent", family: "husband of auntie, father of lina", day: ["fruit_stall", "sell"], sunset: ["rooms_for_rent", "write"], night: ["night_market_gate", "eat"] },
  auntie:  { home: "middle_house", work: "sells fish, knows all the news", family: "wife of uncle, mother of lina", day: ["fish_stall", "sell"], sunset: ["middle_house", "sweep"], night: ["middle_house", "call"] },
  lina:    { home: "middle_house", work: "university student", family: "daughter of uncle and auntie", day: ["university", "study"], sunset: ["bridge_heart", "photo"], night: ["night_market_food", "drink"] },
  nita:    { home: "rooms_for_rent", work: "university student, best marks", family: "from the province, friend of lina", day: ["university_gate", "study"], sunset: ["book_shop", "study"], night: ["rooms_for_rent", "study"] },
  dara:    { home: "rooms_for_rent", work: "new university student", family: "from the province, his mother calls every day", day: ["university_steps", "study"], sunset: ["tea_shop", "drink"], night: ["rooms_for_rent", "call"] },
  student: { home: "rooms_for_rent", work: "student, part-time at the tea shop", family: "roommate of dara", day: ["university", "phone"], sunset: ["tea_shop", "sell"], night: ["street", "eat"] },
  meng:    { home: "rooms_for_rent", work: "says he has a business", family: "friend of dara and bro", day: ["phone_shop", "phone"], sunset: ["badminton_hall", "phone"], night: ["night_market_wheel", "photo"] },
  bro:     { home: "rooms_for_rent", work: "office worker who wants to look rich", family: "friend of meng", day: ["clothes_shop", "photo"], sunset: ["bridge_gate", "photo"], night: ["night_market_gate", "photo"] },
  hour:    { home: "river_house", work: "best friend of songha, always has an idea", family: "lives with his uncle driver", day: ["pier", "phone"], sunset: ["bridge", "photo"], night: ["loklak_shop", "photo"] },
  driver:  { home: "river_house", work: "drives a tuktuk", family: "uncle of hour", day: ["bus_station", "wait"], sunset: ["petrol_station", "wait"], night: ["street", "drink"] },
  boss:    { home: "rich_house", work: "owns the office and the mart", family: "father of sophea", day: ["rich_steps", "call"], sunset: ["rich_house", "call"], night: ["rich_steps", "drink"] },
  sophea:  { home: "rich_house", work: "sells clothes online", family: "daughter of boss, friend of lina", day: ["clothes_shop", "photo"], sunset: ["cafe_terrace", "drink"], night: ["rich_house", "call"] },
  guard:   { home: "village", work: "guards the gate of the rich house", family: "friend of driver", day: ["rich_gate", "guard"], sunset: ["rich_gate", "guard"], night: ["rich_gate", "guard"] },
  teacher: { home: "village", work: "teaches at the village school", family: "sister of doctor", day: ["school", "write"], sunset: ["book_shop", "study"], night: ["home", "study"] },
  doctor:  { home: "street", work: "doctor", family: "brother of teacher", day: ["hospital", "write"], sunset: ["pharmacy", "wait"], night: ["hospital", "call"] },
  nurse:   { home: "street", work: "nurse", family: "cousin of barista", day: ["hospital", "write"], sunset: ["hospital", "drink"], night: ["pharmacy", "wait"] },
  barista: { home: "rooms_for_rent", work: "makes coffee in town", family: "cousin of nurse", day: ["town_coffee", "serve"], sunset: ["town_cafe", "serve"], night: ["town_cafe", "sweep"] },
  waiter:  { home: "rooms_for_rent", work: "serves noodles", family: "works for chef", day: ["noodle_shop", "serve"], sunset: ["noodle_shop", "serve"], night: ["night_market_seafood", "serve"] },
  chef:    { home: "street", work: "owns the noodle shop", family: "boss of waiter", day: ["noodle_shop", "cook"], sunset: ["noodle_shop", "cook"], night: ["night_market_grill", "cook"] },
  mc:      { home: "street", work: "speaks at weddings and festivals", family: "old friend of uncle", day: ["wedding", "talk"], sunset: ["wedding_stage", "talk"], night: ["night_market_show", "talk"] },
  leap:    { home: "village_house", work: "helps cook and sell Lok Lak at night, dances like Bro V", family: "friend of songha and hour", day: ["loklak_shop", "cook"], sunset: ["barber", "photo"], night: ["loklak_shop", "cook"] },
  longheng:{ home: "village_house", work: "drives the remork and swears he brings good luck", family: "friend of songha, hour and leap", day: ["country_palms", "wait"], sunset: ["country_pond", "photo"], night: ["night_market_food", "eat"] },
};
// what it looks like: two poses that change slowly, and what is in the hand
export const DOING = {
  sell: { pose: ["offer", "hips"], speed: .9, talk: 1 }, cook: { pose: ["hold", "reach"], hold: "ladle", speed: 2.6 }, serve: { pose: ["hold", "offer"], hold: "tray", speed: .8 }, sweep: { pose: ["push", "hold"], hold: "broom", speed: 3.2, step: .16 }, farm: { pose: ["push", "reach"], hold: "broom", speed: 2.2, step: .1 },
  carry: { pose: ["carry", "carry"], hold: "box", speed: 1 }, phone: { pose: ["type", "type"], hold: "phone", speed: 1 }, call: { pose: ["phone", "phone"], hold: "phone", speed: 1, talk: 1 }, photo: { pose: ["photo", "hold"], hold: "phoneCam", speed: .6 }, study: { pose: ["hold", "think"], hold: "book", speed: .5 }, write: { pose: ["hold", "point"], hold: "clipboard", speed: .8 },
  eat: { pose: ["eat", "hold"], hold: "skewer", speed: 2 }, drink: { pose: ["sip", "hold"], hold: "icedCup", speed: .7 }, tea: { pose: ["sip", "hold"], hold: "teacup", speed: .6 }, flowers: { pose: ["hold", "reach"], hold: "flower", speed: .8 }, play: { pose: ["cheer", "rest"], speed: 4, hop: .1 }, dance: { pose: ["dance1", "dance2"], speed: 5, hop: .05 }, guard: { pose: ["cross", "hips"], speed: .3 }, wait: { pose: ["cross", "rest"], speed: .4 }, rest: { pose: ["rest", "chest"], speed: .5 }, talk: { pose: ["mic", "cheer"], hold: "mic", speed: 1, talk: 1 },
};
// what people without a name do, and what passes by
const RURAL = "village market market_gate market_inside fish_stall fruit_stall cake_stall drinks_stall noodle_stall coffee_shop school pagoda big_tree well village_house river_house poor_house middle_house rice_field bridge bridge_gate".split(" "), TOWN = "street phone_shop barber noodle_shop loklak_shop clothes_shop pharmacy tea_shop book_shop repair_shop town_coffee town_cafe cafe_terrace hospital university_gate rooms_for_rent bus_station petrol_station badminton_hall".split(" ");
export const CROWD_DOING = p => /market|stall/.test(p) ? ["carry", "eat", "drink", "phone", "wait"] : /univ|school|book/.test(p) ? ["study", "phone", "drink", "wait"] : /mountain|forest|fall|view|camp|lake|river|park|rich/.test(p) ? ["photo", "drink", "phone", "wait"] : ["phone", "drink", "call", "carry", "wait"];
// animals that stay in the background of a place
export const GUESTS = p => /rice_field|field_road/.test(p) ? ["buffalo", "egret", "cow", "egret"] : /poor|middle/.test(p) ? ["hen", "chick", "chick", "pig", "rooster"] : /^(village|well|big_tree|village_house|river_house|fish_stall|bridge_gate)$/.test(p) ? ["hen", "chick", "dog", "cow"] : /pagoda|palace|festival$|university_yard/.test(p) ? ["pigeon", "pigeon", "pigeon", "pigeon", "dog2"] : /forest/.test(p) ? ["elephant"] : /mountain|camp/.test(p) ? ["goat", "goat"] : /market|stall|cafe|shop|street/.test(p) ? ["cat", "dog"] : /park|garden|tulip|playground/.test(p) ? ["dog", "cat2", "pigeon"] : /rich/.test(p) ? ["cat2", "dog2"] : /lake/.test(p) ? ["duck", "duckling"] : [];
export const PASSING = p => RURAL.includes(p) ? ["dog", "bicycle", "chicken", "motorbike", "rooster", "cow"] : TOWN.includes(p) ? ["motorbike", "dog", "bicycle", "motorbike"] : /park|playground|riverside|university$|^palace$/.test(p) ? ["dog", "bicycle", "cat", "dog2"] : /mountain|lake|camp|forest/.test(p) ? ["dog", "goat"] : [];
export function registerPlace(name, d = {}) {
  const list = d.zone === "village" ? RURAL : TOWN;
  if (!list.includes(name)) list.push(name);
  for (const [who, sched] of Object.entries(d.people || {})) {
    if (!LIVES[who]) continue;
    for (const [h, does] of Object.entries(sched || {})) if (h === "day" || h === "sunset" || h === "night") LIVES[who][h] = [name, does];
  }
}
