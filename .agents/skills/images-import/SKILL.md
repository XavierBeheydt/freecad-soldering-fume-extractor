---
name: images-import
description: Add a photo or a screenshot to images/ as a clean PNG. Use when the user gives a phone photo, a render or a slicer screenshot for the README.
---

# Images import

1. Name the file in kebab-case after what it shows (`print-desk-filled.png`,
   `render-iso.png`, `slicer.png`), never after the camera
   (`IMG_1234.png`).
2. Convert it to PNG in `images/`, applying the EXIF rotation and stripping
   all metadata (GPS included):

   ```sh
   magick in.jpeg -auto-orient -strip images/<name>.png
   ```

3. Check the result is upright and has no metadata left:
   `magick identify -verbose images/<name>.png | grep -i -E 'exif|gps'`
   prints nothing.
4. If the image replaces a placeholder of the README, keep the same name;
   otherwise reference it from the README in the same change.
