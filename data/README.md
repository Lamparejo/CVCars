# Data Directory

This directory manages all input, output, and temporary data for the CVCars system.

## Directory Structure

```
data/
├── input/           # Source videos and images
├── output/          # Processed results and annotations
└── temp/           # Temporary processing files
```

## Subdirectory Purpose

### `input/`
Storage for source material:
- Traffic surveillance videos (MP4, AVI, MOV, MKV)
- Individual images for analysis (JPG, PNG, BMP)
- Sample datasets for testing and demonstration

**Supported Formats:**
- Video: MP4, AVI, MOV, MKV
- Image: JPG, JPEG, PNG, BMP

### `output/`
Generated analysis results:
- Annotated videos with detection boxes and tracking IDs
- JSON reports containing statistical data
- Processed images with vehicle annotations
- CSV exports for further analysis

**Output File Types:**
- `processed_*.mp4` - Annotated video files
- `analysis_*.json` - Detailed statistics and metadata
- `annotated_*.jpg` - Processed images
- `report_*.csv` - Tabular data exports

### `temp/`
Temporary processing files:
- Intermediate frame extractions
- Cache files for optimization
- Uploaded files during web interface usage
- Temporary model outputs

**Note:** Files in temp/ are automatically cleaned up after processing completion.

## Usage Guidelines

1. **Input Preparation**: Place source videos/images in `input/` directory
2. **Processing**: System automatically saves results to `output/`
3. **Cleanup**: Temporary files are auto-managed
4. **Organization**: Use descriptive filenames for better tracking

## Storage Recommendations

- **Minimum**: 10GB free space for basic operations
- **Recommended**: 50GB+ for extensive video analysis
- **Backup**: Regular backup of `output/` directory recommended
