# Customer Experience Capability Academy

Revenue Tuesday: 12 CRM/CX streams, 11 sectors, 132 case packs.

Site: https://nbnayak88.github.io/cx-capability-academy/

Moved from `nbnayak88/learning-township`. All enterprises are synthetic; the material is an illustrative learning baseline, not tenant-tested.

## Publishing

`.github/workflows/pages.yml` publishes on every push to `main`. In Settings → Pages, set Source to "GitHub Actions" once.

## Rebuilding the case packs

The builders read some HR pages and workbooks from `learning-township`. With both repositories cloned side by side:

```
# run in the folder that holds both repositories
mkdir -p work/scripts && cd work
ln -s ../cx-capability-academy 02-CRM-Customer-Experience-Capability-Academy-Revenue-Tuesday
ln -s ../learning-township/01-HR-Human-Capital-Capability-Academy-Workforce-Monday .
ln -s ../../learning-township/scripts/build_hr_landing.py scripts/
python3 ../cx-capability-academy/scripts/crm/build_crm_parity.py
```
