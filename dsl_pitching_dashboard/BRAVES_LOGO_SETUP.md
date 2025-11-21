# Braves Logo Setup Instructions

**Status:** Logo placeholder created, need to add actual logo file

## What Was Changed

Updated `utils/ui.py` to display:
- **Left:** Braves logo (80px width)
- **Center:** CLIFFY title (72px font, bold, centered)
- **Right:** Original logo (80px width)

## Current Title Style

**New Settings:**
- Font size: **72px** (up from 28px)
- Font weight: **900** (extra bold)
- Letter spacing: **-2px** (tighter)
- Alignment: **Centered**
- Result: Large, bold, professional title

## Add Braves Logo

### Option 1: Download Official Logo

1. Go to: https://www.mlbstatic.com/team-logos/111.svg
   - Or search "Atlanta Braves logo PNG transparent"

2. Save as: `C:\SmithMachine\dsl_pitching_dashboard\assets\braves_logo.png`

3. Recommended size: 200x200 px or larger (will auto-scale to 80px)

### Option 2: Use Existing File

If you already have a Braves logo file:

```bash
# Copy to assets folder
copy "C:\Path\To\Your\braves_logo.png" "C:\SmithMachine\dsl_pitching_dashboard\assets\braves_logo.png"
```

### Option 3: Create Simple Placeholder

If you don't have a logo yet, create a simple placeholder:

```python
# Run this to create a temporary placeholder
python -c "from PIL import Image, ImageDraw, ImageFont; img = Image.new('RGB', (200, 200), 'white'); draw = ImageDraw.Draw(img); draw.ellipse([10, 10, 190, 190], fill='#CE1141', outline='#13274F', width=5); draw.text((100, 100), 'ATL', fill='white', anchor='mm', font=ImageFont.truetype('arial.ttf', 60)); img.save('C:/SmithMachine/dsl_pitching_dashboard/assets/braves_logo.png')"
```

## File Locations

**Logo Files:**
- Braves logo: `assets/braves_logo.png` (needs to be added)
- Original logo: `assets/logo.svg` (already exists)

**Code Files:**
- Header function: `utils/ui.py` (updated)

## Layout Options

### Current Layout (3 columns):
```
[Braves Logo]    CLIFFY    [Original Logo]
```

### Alternative: Braves Logo Only (left side):
```python
def app_header():
    col1, col2 = st.columns([1, 8])
    with col1:
        st.image("assets/braves_logo.png", width=80)
    with col2:
        st.markdown(
            "<div style='padding-top:10px; font-size:72px; font-weight:900;'>CLIFFY</div>",
            unsafe_allow_html=True,
        )
    st.markdown("---")
```

### Alternative: Braves Logo Only (centered):
```python
def app_header():
    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        st.image("assets/braves_logo.png", width=100)
    
    st.markdown(
        "<div style='text-align:center; font-size:72px; font-weight:900;'>CLIFFY</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
```

## Testing

After adding the logo file:

```bash
cd C:\SmithMachine\dsl_pitching_dashboard
python -m streamlit run Home.py
```

**What to check:**
1. ✅ Title is much larger (72px)
2. ✅ Title is centered
3. ✅ Braves logo appears on left
4. ✅ Original logo appears on right
5. ✅ Everything is aligned properly

## Troubleshooting

### Logo Not Showing
**Problem:** Image not displaying

**Solutions:**
1. Check file exists: `dir C:\SmithMachine\dsl_pitching_dashboard\assets\braves_logo.png`
2. Check file name matches exactly: `braves_logo.png` (case-sensitive)
3. Try absolute path: `st.image("C:/SmithMachine/dsl_pitching_dashboard/assets/braves_logo.png")`

### Logo Too Big/Small
**Problem:** Logo size doesn't look right

**Solution:** Adjust width parameter:
```python
st.image("assets/braves_logo.png", width=100)  # Try different values: 60, 80, 100, 120
```

### Title Too Large
**Problem:** 72px is too big for your screen

**Solution:** Reduce font size:
```python
font-size:60px;  # Or 54px, 48px
```

## Quick Download Commands

### PowerShell (download from MLB):
```powershell
# Download Braves logo from MLB
Invoke-WebRequest -Uri "https://www.mlbstatic.com/team-logos/team-cap-on-light/111.svg" -OutFile "C:\SmithMachine\dsl_pitching_dashboard\assets\braves_logo.svg"
```

### If SVG doesn't work, download PNG:
```powershell
# Download as PNG (may need to find a PNG source)
# Or convert SVG to PNG using online tool: https://cloudconvert.com/svg-to-png
```

## Recommended: Official Braves Assets

**Braves Colors:**
- Navy: `#13274F`
- Red: `#CE1141`
- White: `#FFFFFF`

**Logo Usage:**
- Use official MLB logo when possible
- Respect trademark guidelines
- For internal team use only

## Summary

**What's Updated:**
- ✅ Title font size: 72px (up from 28px)
- ✅ Title weight: 900 (extra bold)
- ✅ Layout: 3 columns with centered title
- ✅ Logo placeholder: Ready for Braves logo

**What You Need To Do:**
1. Download/copy Braves logo to `assets/braves_logo.png`
2. Launch dashboard
3. Admire the large CLIFFY title with Braves branding!

---

**Status:** ✅ Code Updated  
**Next Step:** Add braves_logo.png file  
**Then:** Launch and enjoy! 🎯
