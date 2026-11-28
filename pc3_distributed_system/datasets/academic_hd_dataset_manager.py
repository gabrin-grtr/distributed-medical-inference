"""
Academic High-Definition Medical Dataset Management & Processing Pipeline
Processes peer-reviewed clinical scans at High Definition (128x128, 256x256, up to 512x512).
Strictly separates:
  - Training Partitions (Curated academic benchmark cohorts)
  - Hold-Out Evaluation Test Partitions (Unseen verification catalog grouped by target pathology)
"""

import os
import sys
import json
import base64
import io
from PIL import Image

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
RAW_DIR = os.path.join(BASE_DIR, "academic_raw")
HD_PROCESSED_DIR = os.path.join(BASE_DIR, "academic_hd_processed")
CATALOG_PATH = os.path.join(BASE_DIR, "test_samples_catalog.json")

os.makedirs(HD_PROCESSED_DIR, exist_ok=True)

MODEL_METADATA = {
    "MODEL_01_PNEUMONIA": {
        "name": "Pneumonia & Pulmonary Infiltrates",
        "modality": "Pediatric Chest Radiography (PA / AP)",
        "citation": "Kermany, D. S. et al. (2018). Cell, 172(5), 1122-1131. DOI: 10.1016/j.cell.2018.02.010",
        "region": "Thoracic / Pulmonology",
        "target_cube": "Python Cube (RabbitMQ)"
    },
    "MODEL_02_MELANOMA": {
        "name": "Cutaneous Melanoma & Dysplastic Nevi",
        "modality": "Contact Epiluminescence Dermoscopy",
        "citation": "Tschandl, P. et al. (2018). Nature Scientific Data, 5, 180161. DOI: 10.1038/sdata.2018.161",
        "region": "Dermatology",
        "target_cube": "Python Cube (RabbitMQ)"
    },
    "MODEL_03_GLIOMA": {
        "name": "Brain Glioma & Neoplasms",
        "modality": "Axial Magnetic Resonance Imaging (T1-CE / T2-FLAIR)",
        "citation": "Menze, B. H. et al. (2015). IEEE TMI, 34(10), 1993-2024. DOI: 10.1109/TMI.2014.2377694",
        "region": "Neuroradiology",
        "target_cube": "C++ OpenMP Cube (Port 9020)"
    },
    "MODEL_04_RETINOPATHY": {
        "name": "Diabetic Retinopathy & Exudates",
        "modality": "Digital Color Fundus Photography",
        "citation": "Decenciere, E. et al. (2014). Image Anal. Stereol., 33(3), 231-234. DOI: 10.5566/ias.1155",
        "region": "Ophthalmology / Retina",
        "target_cube": "Rust Threaded Cube (Port 9040)"
    },
    "MODEL_05_CARCINOMA": {
        "name": "Breast Carcinoma & Masses",
        "modality": "B-Mode Breast Ultrasonography",
        "citation": "Al-Dhabyani, W. et al. (2020). Data in Brief, 28, 104863. DOI: 10.1016/j.dib.2019.104863",
        "region": "Oncology / Senology",
        "target_cube": "Java ThreadPool Cube (Port 9050)"
    },
    "MODEL_06_FRACTURE": {
        "name": "Musculoskeletal Fractures & Cortical Step-Offs",
        "modality": "Extremity Plain Radiography",
        "citation": "Rajpurkar, P. et al. (2018). PLOS Medicine / arXiv:1712.06957 (Stanford MURA)",
        "region": "Traumatology / Orthopedics",
        "target_cube": "C++ OpenMP Cube (Port 9020)"
    },
    "MODEL_07_COVID19": {
        "name": "COVID-19 Viral Pneumonitis",
        "modality": "Chest Computed Tomography & Radiography",
        "citation": "Chowdhury, M. E. et al. (2020). IEEE Access, 8, 132665-132676. DOI: 10.1109/ACCESS.2020.3010287",
        "region": "Pulmonology / Infectious Disease",
        "target_cube": "Python Cube (RabbitMQ)"
    },
    "MODEL_08_TUBERCULOSIS": {
        "name": "Pulmonary Tuberculosis & Cavitary Lesions",
        "modality": "Digital Chest Radiography (PA)",
        "citation": "Jaeger, S. et al. (2014). IEEE TMI, 33(2), 233-241. DOI: 10.1109/TMI.2013.2284099 (NIH / Shenzhen)",
        "region": "Infectious Disease / Mycobacteriology",
        "target_cube": "Python Cube (RabbitMQ)"
    },
    "MODEL_09_CATARACT": {
        "name": "Ocular Cataract & Lens Opacification",
        "modality": "Digital Ophthalmic Fundus & Slit-Lamp Photography",
        "citation": "Clinical Ophthalmic Evaluation Dataset (LOCS III standard)",
        "region": "Ophthalmology / Anterior Segment",
        "target_cube": "Go Goroutines Cube (Port 9030)"
    },
    "MODEL_10_GLAUCOMA": {
        "name": "Glaucomatous Optic Neuropathy",
        "modality": "Digital Optic Nerve Head Photography",
        "citation": "Decenciere, E. et al. / Clinical Cup-to-Disc Evaluation Standard",
        "region": "Ophthalmology / Glaucoma",
        "target_cube": "Go Goroutines Cube (Port 9030)"
    }
}

def process_file_to_hd(image_path, target_dim=512, hd_preview_dim=512):
    """
    Reads an authentic clinical scan, normalizes it to target_dim (strictly 512x512) for matrix input,
    and produces a high-definition base64 JPEG preview for sharp web rendering.
    """
    try:
        with Image.open(image_path) as img:
            img = img.convert("L")  # Grayscale

            # High definition visual preview (512x512)
            hd_img = img.resize((hd_preview_dim, hd_preview_dim), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            hd_img.save(buf, format="JPEG", quality=88)
            hd_b64 = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

            # Mathematical input matrix (512x512)
            mat_img = img.resize((target_dim, target_dim), Image.Resampling.LANCZOS)
            pixels = list(mat_img.getdata())
            matrix = []
            for r in range(target_dim):
                row = []
                for c in range(target_dim):
                    val = pixels[r * target_dim + c] / 255.0
                    row.append(round(val, 3))
                matrix.append(row)

            return matrix, hd_b64
    except Exception as e:
        print(f"[-] Error processing {image_path}: {e}")
        return None, None

def build_hd_datasets_and_catalog(target_dim=512, hd_preview_dim=512):
    """
    Scans academic_raw, creates train/test HD partitions, and generates
    the decoupled test catalog grouped exclusively per model.
    """
    print(f"============================================================================")
    print(f"[HD Pipeline] Building High-Definition Datasets (Matrix: {target_dim}x{target_dim}, Visual: {hd_preview_dim}x{hd_preview_dim})")
    print(f"============================================================================")

    test_catalog = []
    manifest = {}

    for model_id, meta in sorted(MODEL_METADATA.items()):
        model_raw_dir = os.path.join(RAW_DIR, model_id)
        if not os.path.exists(model_raw_dir):
            print(f"  [!] Missing raw directory for {model_id}")
            continue

        all_files = sorted(os.listdir(model_raw_dir))
        norm_files = [f for f in all_files if f.startswith("norm_")]
        path_files = [f for f in all_files if f.startswith("path_")]

        print(f"  [*] Processing {model_id}: {len(norm_files)} normal + {len(path_files)} pathology scans...")

        # Separate into training cohort and rich independent hold-out test cohort (3-4 pathology + 3-4 controls per model)
        num_test_norm = min(4, max(3, len(norm_files) // 3))
        num_test_path = min(4, max(3, len(path_files) // 3))

        train_norm_files = norm_files[:-num_test_norm]
        test_norm_files = norm_files[-num_test_norm:]

        train_path_files = path_files[:-num_test_path]
        test_path_files = path_files[-num_test_path:]

        train_samples = []
        for f in train_norm_files:
            mat, _ = process_file_to_hd(os.path.join(model_raw_dir, f), target_dim, hd_preview_dim)
            if mat: train_samples.append((mat, 0))

        for f in train_path_files:
            mat, _ = process_file_to_hd(os.path.join(model_raw_dir, f), target_dim, hd_preview_dim)
            if mat: train_samples.append((mat, 1))

        # Build hold-out test cases for this specific model
        model_test_cases = []

        # 1. Pathology Positive Test Cases
        for idx, f in enumerate(test_path_files, 1):
            mat, b64 = process_file_to_hd(os.path.join(model_raw_dir, f), target_dim, hd_preview_dim)
            if mat and b64:
                case_id = f"{model_id}_CASE_{idx:02d}_PATH"
                clean_name = f.replace("path_", "").split(".")[0].replace("_", " ").title()
                case_item = {
                    "case_id": case_id,
                    "model_id": model_id,
                    "case_title": f"Confirmed Clinical Case #{idx}: {meta['name']} ({clean_name})",
                    "sample_type": "PATHOLOGY_CONFIRMED",
                    "ground_truth": "PATHOLOGY DETECTED (POSITIVE)",
                    "modality": meta["modality"],
                    "citation": meta["citation"],
                    "anatomical_region": meta["region"],
                    "target_cube": meta["target_cube"],
                    "resolution": f"{target_dim}x{target_dim} (Input) / {hd_preview_dim}x{hd_preview_dim} (Visual)",
                    "image_b64": b64,
                    "image_matrix": mat
                }
                model_test_cases.append(case_item)
                test_catalog.append(case_item)

        # 2. Normal Control Test Cases
        for idx, f in enumerate(test_norm_files, 1):
            mat, b64 = process_file_to_hd(os.path.join(model_raw_dir, f), target_dim, hd_preview_dim)
            if mat and b64:
                case_id = f"{model_id}_CASE_{idx:02d}_NORM"
                clean_name = f.replace("norm_", "").split(".")[0].replace("_", " ").title()
                case_item = {
                    "case_id": case_id,
                    "model_id": model_id,
                    "case_title": f"Verified Normal Control #{idx}: {meta['name']} ({clean_name})",
                    "sample_type": "NORMAL_CONTROL",
                    "ground_truth": "NORMAL / BENIGN (NEGATIVE)",
                    "modality": meta["modality"],
                    "citation": meta["citation"],
                    "anatomical_region": meta["region"],
                    "target_cube": meta["target_cube"],
                    "resolution": f"{target_dim}x{target_dim} (Input) / {hd_preview_dim}x{hd_preview_dim} (Visual)",
                    "image_b64": b64,
                    "image_matrix": mat
                }
                model_test_cases.append(case_item)
                test_catalog.append(case_item)

        # Save HD processed dataset partition
        hd_dataset_file = os.path.join(HD_PROCESSED_DIR, f"{model_id.lower()}_hd_{target_dim}.json")
        with open(hd_dataset_file, "w", encoding="utf-8") as f:
            json.dump({
                "model_id": model_id,
                "pathology_name": meta["name"],
                "target_dim": target_dim,
                "train_samples_count": len(train_samples),
                "test_samples_count": len(model_test_cases),
                "train_samples": train_samples
            }, f)

        manifest[model_id] = {
            "name": meta["name"],
            "modality": meta["modality"],
            "citation": meta["citation"],
            "region": meta["region"],
            "target_cube": meta["target_cube"],
            "train_count": len(train_samples),
            "test_count": len(model_test_cases)
        }
        print(f"    [✓] {model_id}: {len(train_samples)} HD train samples + {len(model_test_cases)} exclusive hold-out test cases saved.")

    # Save test catalog to standard path for web client and inspector
    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(test_catalog, f, indent=2)

    # Save HD manifest
    manifest_path = os.path.join(BASE_DIR, "academic_hd_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print("============================================================================")
    print(f"[SUCCESS] High-Definition Catalog Generated ({len(test_catalog)} exclusive cases across all 10 models).")
    print(f"  Catalog Path: {CATALOG_PATH}")
    print(f"============================================================================")

if __name__ == "__main__":
    dim = int(sys.argv[1]) if len(sys.argv) > 1 else 512
    build_hd_datasets_and_catalog(target_dim=dim, hd_preview_dim=512)
