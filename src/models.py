"""GPU adapters based on the pilot notebook. Import only for an authorized run."""
import time
import numpy as np
import torch
import torch.nn.functional as F

def load(name, conf):
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU required")
    if name == "sam3":
        from transformers import Sam3Processor, Sam3Model
        processor = Sam3Processor.from_pretrained("facebook/sam3")
        model = Sam3Model.from_pretrained("facebook/sam3",dtype=torch.float32,
                                         attn_implementation="eager").to("cuda").eval()
        def predict(image, prompt,
                         threshold=0.5,
                         mask_threshold=0.5):

            torch.cuda.synchronize()
            start = time.perf_counter()

            with torch.inference_mode():

                inputs = processor(
                    images=image,
                    text=prompt,
                    return_tensors="pt"
                ).to("cuda")

                outputs = model(**inputs)

                # Orijinal güven skoru hesaplaması
                scores = outputs.pred_logits.sigmoid()

                if outputs.presence_logits is not None:
                    scores = (
                        scores *
                        outputs.presence_logits.sigmoid()
                    )

                # Güven eşiğini geçen maskeler
                keep = scores[0] > threshold

                selected_masks = outputs.pred_masks[0][keep]
                pred_count = int(keep.sum().item())

                # Birleşik segmentasyon maskesi
                union_mask = torch.zeros(
                    (image.height, image.width),
                    dtype=torch.bool,
                    device="cuda"
                )

                # Maskeleri tek tek işle
                for mask_logits in selected_masks:

                    mask = mask_logits.sigmoid()

                    resized_mask = F.interpolate(
                        mask[None, None],
                        size=(image.height, image.width),
                        mode="bilinear",
                        align_corners=False
                    )[0, 0]

                    union_mask |= (
                        resized_mask > mask_threshold
                    )

                pred_mask = union_mask.cpu().numpy()

            torch.cuda.synchronize()
            elapsed = time.perf_counter() - start

            return pred_mask, pred_count, {}



        return predict
    if name == "dino_sam21":
        from transformers import AutoProcessor, AutoModelForZeroShotObjectDetection, Sam2Processor, Sam2Model


        DINO_ID = "IDEA-Research/grounding-dino-base"
        SAM2_ID = "facebook/sam2.1-hiera-large"

        start = time.perf_counter()

        # Grounding DINO
        dino_processor = AutoProcessor.from_pretrained(DINO_ID)

        dino_model = AutoModelForZeroShotObjectDetection.from_pretrained(
            DINO_ID,
            dtype=torch.float32
        ).to("cuda").eval()

        print("Grounding DINO hazır.")

        # SAM 2.1
        sam2_processor = Sam2Processor.from_pretrained(SAM2_ID)

        sam2_model = Sam2Model.from_pretrained(
            SAM2_ID,
            dtype=torch.float32
        ).to("cuda").eval()

        print("SAM 2.1 hazır.")

        def predict(image, prompt):

            dino_text = prompt.strip().rstrip(".") + "."

            torch.cuda.synchronize()
            start = time.perf_counter()

            pred_mask = np.zeros(
                (image.height, image.width), dtype=bool
            )

            with torch.inference_mode():

                dino_inputs = dino_processor(
                    images=image,
                    text=dino_text,
                    return_tensors="pt"
                ).to("cuda")

                dino_outputs = dino_model(**dino_inputs)

                detection = dino_processor.post_process_grounded_object_detection(
                    dino_outputs,
                    input_ids=dino_inputs["input_ids"],
                    threshold=0.25,
                    text_threshold=0.25,
                    target_sizes=[(image.height, image.width)]
                )[0]

                boxes = detection["boxes"].detach().cpu()
                pred_count = len(boxes)

                details = dict(boxes=boxes.tolist(), scores=detection["scores"].cpu().tolist())
                del dino_inputs, dino_outputs, detection

                if pred_count > 0:

                    sam_inputs = sam2_processor(
                        images=image,
                        input_boxes=[boxes.tolist()],
                        return_tensors="pt"
                    ).to("cuda")

                    sam_outputs = sam2_model(
                        **sam_inputs,
                        multimask_output=False
                    )

                    raw_masks = sam_outputs.pred_masks.detach().cpu()
                    original_sizes = sam_inputs["original_sizes"].cpu()

                    del sam_inputs, sam_outputs

                    for idx in range(raw_masks.shape[1]):

                        processed = sam2_processor.post_process_masks(
                            raw_masks[:, idx:idx+1],
                            original_sizes,
                            mask_threshold=0.0,
                            binarize=True
                        )[0]

                        mask = processed.reshape(
                            -1, image.height, image.width
                        ).bool().any(dim=0).numpy()

                        pred_mask |= mask

                        del processed, mask

                    del raw_masks, original_sizes

            torch.cuda.synchronize()
            elapsed = time.perf_counter() - start

            return pred_mask, pred_count, details



        return predict
    if name != "yoloe":
        raise ValueError(name)
    from ultralytics import YOLOE
    net = YOLOE("yoloe-26l-seg.pt")
    net.to("cuda")
    net.model.eval()

    @torch.inference_mode()
    def predict(image, prompt):
        net.set_classes([prompt], net.get_text_pe([prompt]))
        result = net.predict(source=np.asarray(image)[:,:,::-1].copy(), conf=conf,
                             imgsz=960, retina_masks=True, device=0, verbose=False)[0]
        mask = np.zeros((image.height, image.width), bool)
        if result.masks is not None:
            for part in result.masks.data:
                mask |= part.cpu().numpy().astype(bool)
        elif len(result.boxes):
            raise ValueError("Boxes without masks")
        return mask, len(result.boxes), {}
    return predict
