# Video Formats Guide - CVCars System

## Tested and Functional Codecs

Based on tests performed on MY system, the following codecs are operational:

### Recommended Codecs (Best Compatibility)

1. **XVID (.avi)**
   - Excellent compatibility
   - Works with any media player
   - Good quality output
   - Slightly larger file sizes

2. **H264 (.mp4)**
   - Optimal quality output
   - Smaller file sizes
   - Some OpenCV warnings (but functional)
   - Modern standard format

3. **MJPG (.avi)**
   - Always functional
   - Good compatibility
   - Large file sizes
   - Suitable for debugging

### Current Priority Order

The system will attempt codecs in this sequence:

1. **XVID** → .avi files (most reliable)
2. **H264** → .mp4 files (best quality)
3. **MJPG** → .avi files (reliable fallback)
4. **mp4v** → .mp4 files (last resort)

## Troubleshooting

### If video does not play

1. **Check file extension**: The system automatically changes extension (.mp4 or .avi)
2. **Test different media players**:
   - VLC Media Player (recommended)
   - Windows Media Player
   - Browser-based players
3. **Review logs**: The system reports which codec was used

### Recommended Media Players

- **VLC Media Player**: Plays virtually all formats
- **MPV Player**: Lightweight and compatible
- **Windows Media Player**: For .avi files

---
System updated: 08/08/2025
