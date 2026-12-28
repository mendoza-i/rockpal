# RockPal

**A tiny 3D world for the world's calmest pet.**

RockPal sells pet rocks, so the website lets you play with one. Three smiling rocks sit around the puffy word RockPal. Pick one up and it looks at you. Drop it and the letters squish. By the time visitors reach the shop, they already have a favorite.

![RockPal on a desktop screen](docs/desktop.jpg)

## What the shop owner gets

- **A first screen people play with.** The rocks can be picked up, dropped and petted, and the letters are soft.
- **A family, not a product list.** Each rock has a face, a personality and a live 3D portrait to turn around.
- **A house to look around.** A little room that changes from sunrise to fairy lights over six hours.
- **A family album.** Photos from the first RockPal website, on a picnic cloth.
- **A dressing room.** Hats, a flower crown, a ribbon bow, a cushion, a name and a running total.
- **Adoption papers.** A certificate with the visitor's own dressed rock on it, ready to print.
- **A chat helper.** It writes an order in three taps and answers questions in English and common Taglish. It is automatic, not AI, and sends nothing.
- **Works for everyone.** Phone to wide desktop, keyboard, reduced motion, a button that pauses all animation, and still pictures for browsers without 3D.

![The rocks' house at night](docs/house.jpg)
![RockPal on a phone](docs/phone.jpg)

## Before it becomes a real shop

This is a demo by Ian Mendoza. The shop, prices, sizes and policies are samples. To make it real:

1. **Check the photos.** The pictures in `assets/photos` came with the first version of the site. Use them commercially only if you own them or have a license. If not, swap in photos of the real rocks with the same file names.
2. Confirm every price, size, material, delivery time and the return policy. Check the return policy against local consumer law.
3. Put the shop's chat link in `channel` at the top of `assets/js/chat.js`, and connect the order form to a real checkout or inbox.
4. In `index.html`, remove the demo line in the footer and the `noindex` tag, and put the live address in front of the share image.

---

## For developers

Plain HTML, CSS and JavaScript, plus one library (three.js, included). There is nothing to install or build. Open `index.html`, or upload the folder to Vercel, Netlify or GitHub Pages.

| To change | Go to |
|---|---|
| Rock names, sizes and prices | the `kind` blocks in `index.html`. Every other price on the page is copied from there. |
| Hat and cushion prices | `data-price` and the text beside it, in the form in `index.html` |
| Album photos and captions | the Album section in `index.html`, and `assets/photos`. The three photos on the house wall are inside `assets/house/room.js`. |
| Answers to questions | the Questions section in `index.html`. The chat reads the same text. |
| Colors, fonts and shapes | the top of `assets/css/style.css` |
| Chat greeting, steps and words | the `CHAT` block at the top of `assets/js/chat.js` |

```
index.html              the page
assets/css/style.css    all styles
assets/js/stage.js      the small 3D engine: one renderer shared by every scene
assets/js/friends.js    builds a rock: eyes, smile, hats, turning
assets/js/hero.js       the first screen: soft letters and physics
assets/js/family.js     the three portraits
assets/js/house.js      the house and its six hours
assets/js/adopt.js      the dressing room, the form and the papers
assets/js/chat.js       the chat helper
assets/js/motion.js     shared motion and corner buttons
assets/js/models.js     3D shapes (made by the scripts, no need to edit)
assets/house            the room and its light, loaded only when needed
assets/photos           the old photos
artwork-source/         the Python scripts that sculpt everything in Blender
```

### Artwork, fonts and library

The 3D artwork was made for this project with the scripts in `artwork-source` (Python and Blender's `bpy` module). Fonts are Bagel Fat One, Nunito and Gaegu, under the SIL Open Font License. three.js is under the MIT License. The licenses are next to the files.
