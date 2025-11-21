# Title & Logo Update Summary

**Date:** November 20, 2025  
**Changes:** Enlarged CLIFFY title + Added Braves branding  
**Status:** ✅ COMPLETE (with placeholder logo)

## What Changed

### 1. Title Size - MUCH LARGER! 📈

**Before:**
- Font size: 28px
- Weight: 700 (bold)
- Alignment: Left

**After:**
- Font size: **72px** (2.5x larger!)
- Weight: **900** (extra bold)
- Alignment: **Centered**
- Letter spacing: **-2px** (tighter, more modern)

**Result:** Big, bold, professional title that commands attention!

---

### 2. Layout - 3 Column Design

**New Structure:**
```
┌─────────────┬────────────────────┬─────────────┐
│ Braves Logo │      CLIFFY        │ Original    │
│   (80px)    │     (Centered)     │   Logo      │
│             │     (72px bold)    │   (80px)    │
└─────────────┴────────────────────┴─────────────┘
```

**Columns:**
- **Left (1):** Braves logo placeholder
- **Center (6):** CLIFFY title (large, centered)
- **Right (1):** Original logo.svg

---

### 3. Braves Logo - Smart Placeholder

**Current State:**
Since the Braves logo file doesn't exist yet, the code shows a **red circular placeholder** with "ATL" in white text.

**Placeholder Specs:**
- Size: 80x80px
- Background: Braves red (#CE1141)
- Shape: Circle (border-radius: 50%)
- Text: "ATL" in white, bold, 24px
- Auto-detects when real logo is added

**Code Logic:**
```python
if os.path.exists("assets/braves_logo.png"):
    st.image("assets/braves_logo.png", width=80)
else:
    # Show red circular "ATL" placeholder
    st.markdown("<div style='...'>ATL</div>", unsafe_allow_html=True)
```

---

## How to Add Real Braves Logo

### Option 1: Download from Web

**Step 1 - Download:**
1. Go to Google Images: "Atlanta Braves logo PNG transparent"
2. Find official logo (ideally 500x500px or larger)
3. Download to your computer

**Step 2 - Copy to Assets:**
```bash
# Copy to correct location
copy "C:\Downloads\braves_logo.png" "C:\SmithMachine\dsl_pitching_dashboard\assets\braves_logo.png"
```

**Step 3 - Reload:**
- Refresh the dashboard
- Real logo will automatically replace placeholder!

---

### Option 2: Use Official MLB Logo

**MLB Static URL:**
```
https://www.mlbstatic.com/team-logos/team-cap-on-light/111.svg
```

**Manual Download:**
1. Open URL in browser
2. Right-click → Save As
3. Save as: `braves_logo.svg` or `braves_logo.png`
4. Copy to: `C:\SmithMachine\dsl_pitching_dashboard\assets\`

**Update code if using SVG:**
```python
# In ui.py, change:
braves_logo_path = "assets/braves_logo.svg"  # Instead of .png
```

---

### Option 3: You Provide the File

If you already have the Braves logo:

1. **Find your logo file**
2. **Copy to assets folder:**
   ```
   C:\SmithMachine\dsl_pitching_dashboard\assets\braves_logo.png
   ```
3. **Done!** Dashboard will auto-detect it

---

## Current Visual Preview

### With Placeholder (Current):
```
┌─────────┬─────────────────┬─────────┐
│         │                 │         │
│  (ATL)  │    CLIFFY       │  [SVG]  │
│  Red    │   BIG BOLD      │         │
│  Circle │   CENTERED      │         │
└─────────┴─────────────────┴─────────┘
```

### After Adding Real Logo:
```
┌─────────┬─────────────────┬─────────┐
│         │                 │         │
│ [Braves]│    CLIFFY       │  [SVG]  │
│  Logo   │   BIG BOLD      │         │
│         │   CENTERED      │         │
└─────────┴─────────────────┴─────────┘
```

---

## File Changes

### Modified Files:
1. **`utils/ui.py`** ✅
   - Updated `app_header()` function
   - Changed from 2 columns to 3 columns
   - Increased title font: 28px → 72px
   - Added Braves logo placeholder
   - Auto-detects real logo when added

### Files Needed:
1. **`assets/braves_logo.png`** ⏳ (add this file)
   - Recommended size: 200x200px or larger
   - Format: PNG with transparency (or SVG)
   - Will auto-replace placeholder

### Existing Files:
1. **`assets/logo.svg`** ✅ (already exists, still used)

---

## Testing

### Step 1: Launch Dashboard
```bash
cd C:\SmithMachine\dsl_pitching_dashboard
python -m streamlit run Home.py
```

### Step 2: Check Title
✅ **What to verify:**
- Title says "CLIFFY"
- Title is MUCH larger than before (72px)
- Title is centered
- Title is extra bold

### Step 3: Check Logos
✅ **What you'll see:**
- **Left:** Red circle with "ATL" (placeholder)
- **Center:** Large "CLIFFY" title
- **Right:** Original logo.svg

### Step 4: Add Real Logo (Optional Now)
1. Get Braves logo file
2. Save as: `assets/braves_logo.png`
3. Refresh dashboard
4. ✅ Red placeholder → Real Braves logo

---

## Customization Options

### Want Different Title Size?

**Make it even bigger:**
```python
font-size:96px;  # Even more dramatic!
```

**Make it slightly smaller:**
```python
font-size:60px;  # Still large but less dramatic
```

---

### Want Different Layout?

**Option A: Braves Logo Only (Left)**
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

**Option B: Logo Above Title (Centered)**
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

**Option C: Remove Original Logo.svg**
```python
# Just remove the col3 section entirely
def app_header():
    col1, col2 = st.columns([1, 7])
    with col1:
        st.image("assets/braves_logo.png", width=80)
    with col2:
        st.markdown(
            "<div style='text-align:center; padding-top:10px; font-size:72px; font-weight:900;'>CLIFFY</div>",
            unsafe_allow_html=True,
        )
    st.markdown("---")
```

---

### Want Different Colors?

**Add Braves-themed colors to title:**
```python
st.markdown(
    "<div style='text-align:center; padding-top:10px; font-size:72px; font-weight:900; color:#CE1141;'>CLIFFY</div>",
    unsafe_allow_html=True,
)
```

**Color Options:**
- Braves Red: `#CE1141`
- Braves Navy: `#13274F`
- White: `#FFFFFF`

---

## Braves Colors Reference

**Official Braves Colors:**
- **Primary Red:** `#CE1141`
- **Navy Blue:** `#13274F`
- **White:** `#FFFFFF`

**Used in placeholder:**
- Background: Braves Red (#CE1141)
- Text: White (#FFFFFF)

---

## Troubleshooting

### Title Not Bigger
**Problem:** Title still looks small

**Solution:** 
1. Hard refresh browser: `Ctrl + Shift + R`
2. Clear Streamlit cache: Click "Clear Cache & Reload" on Home page
3. Restart Streamlit server

---

### Placeholder Not Showing
**Problem:** No logo on left side

**Solution:**
1. Check code was updated: `type C:\SmithMachine\dsl_pitching_dashboard\utils\ui.py`
2. Verify import os is at top of function
3. Restart Streamlit

---

### Want to Hide Placeholder
**Problem:** Don't want red "ATL" circle

**Solution - Just leave space:**
```python
with col1:
    st.write("")  # Empty space instead of placeholder
```

**Or remove left column entirely** (see customization options above)

---

## Summary

**What's Live Now:**
- ✅ CLIFFY title is 72px (huge!)
- ✅ Title is centered
- ✅ Title is extra bold (900 weight)
- ✅ 3-column layout
- ✅ Braves placeholder (red "ATL" circle)
- ✅ Original logo still showing

**What You Can Do:**
- ✅ Launch dashboard now - looks great with placeholder!
- ⏳ Add real Braves logo later (optional)
- ✅ Placeholder will auto-swap when logo file added

**Files to Add (Optional):**
- `assets/braves_logo.png` (200x200px recommended)

**Next Step:**
```bash
cd C:\SmithMachine\dsl_pitching_dashboard
python -m streamlit run Home.py
```

**Enjoy your new bold, branded dashboard!** ⚾🎯

---

**Status:** ✅ COMPLETE  
**Title Size:** 72px (HUGE!)  
**Braves Logo:** Placeholder active, ready for real logo  
**Test:** Launch and admire! 🚀
