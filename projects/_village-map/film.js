// A flying tour of the village. Copy this file as the start of a new story.
import { loadVillage, flyPath, studio, play } from "./village.js";
import { makePerson, dara, mae } from "./people.js";

const TIME = new URLSearchParams(location.search).get("time") || document.documentElement.dataset.time || "day";
play(19, async () => {
  const { scene, camera, render } = studio(document.getElementById("scene"));
  const village = await loadVillage(scene, { time: TIME });
  const home = village.spot("spot_house_mae"), opt = { notice: 16.1, tint: village.tint, talk: () => false };
  const people = [
    makePerson(scene, dara, { ...opt, x: home.x, z: home.z + .85, talk: t => t > 14.3 && t < 15.8 }),
    makePerson(scene, mae, { ...opt, x: home.x - .1, z: home.z - .85, talk: t => t > 12 && t < 14.3 }),
  ];
  const fly = flyPath([
    [0,    [-52, 17, 84],   [-40, 3, 40]],
    [2.6,  [-40, 5.5, 57],  [-26, 3.5, 26]],
    [4.8,  [-25, 8.5, 36],  [-6, 3, 4]],
    [6.6,  [-3, 7.5, 20],   [0, 5, -20]],
    [8.4,  [0, 5.5, -4],    [2, 8, -50]],
    [10.2, [8, 12.5, -13],  [32, 3, -8]],
    [11.8, [31, 12, -9],    [47, 0, 9]],
    [13.2, [32, 6.5, 9],    [18, 1, 18]],
    [14.9, [14, 2.1, 16.4], [0, 1.9, 17]],
    [16.6, [home.x + 7.4, 1.9, home.z + 1.6], [home.x, 1.5, home.z]],
    [19,   [home.x + 6.7, 1.6, home.z - 1.1],  [home.x, 1.6, home.z]],
  ]);
  return t => { fly(t, camera); village.update(t, camera); people.forEach(p => p.update(t, camera)); render(); };
});
