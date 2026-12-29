# Changing the model

## Find the right file

| Place | File in `src/campus` |
|---|---|
| Position, size and doors of a building | `build.py` |
| Main gate and guard post | `grounds/gate.py` |
| Garden behind the gate | `grounds/garden.py` |
| Roads and paths | `grounds/roads.py` |
| Basketball and badminton courts | `grounds/court.py` |
| Bike and car parking | `grounds/bike_parking.py`, `grounds/car_park.py` |
| Emblem, boundary wall and shared fronts | `buildings/facades.py` |
| B Block, E Block and Architecture | `buildings/map_fronts.py` |
| C Block, D Block and table tennis | `buildings/photo_fronts.py` |
| Library | `buildings/library_research.py`, `buildings/library_back.py` |
| Canteen, garage, Makerspace, Robotics | the file with that name in `buildings` |
| Saraswati Temple and sitting pavilion | `buildings/temple.py`, `buildings/pavilion.py` |
| Wall paintings and statues | `art` |
| Water points and smaller fittings | `grounds/campus_walk.py`, `grounds/water_details.py` |

## Draw something

```python
from campus.core.primitives import box, disk, group

def bin_beside_path():
    group('Bin beside the path')                          # name of the next shapes
    box(700, 500, 3, 3, .6, 6, '2f6f4a')                  # x, z, width, depth, foot, height, colour
    disk(700, 500, 1.2, 6.6, .4, '222222')                # x, z, radius, foot, height, colour
```

Call the function from `buildings()` or `grounds()` in `build.py`.

- `box` and `disk` count as solid when they are tall enough. A walker steps over anything up to 3.15 units and passes under anything that starts above 10.5.
- `line`, `surface`, `push` and `curved` only draw. Use them for ground, thin or decorative parts.
- `core` only blocks. Use it for a simple solid inside a rounded plant or vehicle.
- `local(site, x, z)` turns a position on a building into a position on the plan.

## Before you send it

1. Run `python build.py`. The world stage stops if a place can no longer be reached.
2. Look for flicker, gaps and floating parts, close up and from the overview.
3. Run `npm test` and `npm run test:walk`.
4. Don't commit new visibility lists unless the maintainer asks. They are made once, before publishing.
5. State in the pull request what you saw yourself and what you estimated.
