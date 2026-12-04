# NavCam stereo pairing rule

Source: Chandrayaan-3 NavCam PDS4 Data Products and Archive SIS, Section 6.5, Tables 21 and 22.

## What the SIS says
- File names encode the camera side (l = left, r = right), the observation timestamp, and other fields (mission phase, data type, product name, ground station, rover mobility ID).
- Table 22 gives a left/right example that shares all fields except the camera letter. Its timestamps are identical.
- The SIS does not specify a maximum time difference between left and right images.

## What we found in the data
- Exact timestamp matching gives 0 pairs. Left and right timestamps differ.
- Matching on all other fields gives 47 groups, each with both a left and a right image.
- The gaps between matched timestamps are about 0.3 to 1 second.
- Nine groups contain more than one exposure, so the timestamp is needed to choose between them.

## Rule we use
1. Group images by every filename field except the camera letter and the timestamp.
2. Within each group, pair left and right images by nearest timestamp, closest pairs first.
3. Accept a pair if the gap is 60 seconds or less. This is our choice. The observed gaps are 30 to 43 seconds, so 60 seconds catches all of them without accepting unrelated images. It is not from the SIS.
4. Anything unpaired is written to flagged.csv for supervisor review.