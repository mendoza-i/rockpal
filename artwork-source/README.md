# How the artwork is made

Everything is sculpted by Python. You only need this if you want to change a shape or a color.

```
pip install bpy numpy scipy scikit-image pillow
python toys.py                 puffy letters, hearts, stars and the bow
python friends.py              the three rocks and their hats
python house.py look 21        a quick picture of the house at 9 PM
python house.py bake 2048 16   paints six hours of light onto the room (about 20 minutes)
python carrier.py              the picture of the box
python pieces.py               the things in the box, one by one
python pack.py                 puts the results into the website
```

Good first change: open `friends.py`, find `FRIENDS`, and move an eye. `eye` is its size, how far apart, and how high.
