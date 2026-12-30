from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# Page setup and base style
for s in doc.sections:
    s.top_margin = Cm(2.0)
    s.bottom_margin = Cm(2.0)
    s.left_margin = Cm(2.2)
    s.right_margin = Cm(2.2)

normal = doc.styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(4)

for name, size, color, space_before in [
    ('Heading 1', 15, RGBColor(0x1F, 0x4E, 0x79), 14),
    ('Heading 2', 12, RGBColor(0x1F, 0x4E, 0x79), 10),
    ('Heading 3', 11, RGBColor(0x33, 0x33, 0x33), 8),
]:
    st = doc.styles[name]
    st.font.name = 'Calibri'
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = color
    st.paragraph_format.space_before = Pt(space_before)
    st.paragraph_format.space_after = Pt(3)
    st.paragraph_format.keep_with_next = True


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def para(text, bold=False, italic=False, size=None, align=None, space_after=4):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if align:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    return p


def rich(parts, style=None, space_after=3):
    """parts = list of (text, bold) tuples."""
    p = doc.add_paragraph(style=style)
    for text, bold in parts:
        r = p.add_run(text)
        r.bold = bold
    p.paragraph_format.space_after = Pt(space_after)
    return p


def bullets(items, style='List Bullet'):
    for it in items:
        if isinstance(it, tuple):
            p = doc.add_paragraph(style=style)
            r1 = p.add_run(it[0])
            r1.bold = True
            p.add_run(it[1])
        else:
            doc.add_paragraph(it, style=style)


def table(headers, rows, widths=None, header_fill='1F4E79'):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ''
        p = hdr[i].paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(hdr[i], header_fill)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ''
            p = cells[i].paragraphs[0]
            r = p.add_run(str(val))
            r.font.size = Pt(9.5)
            p.paragraph_format.space_after = Pt(0)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# ---------------- TITLE ----------------
para('ICT UNIVERSITY', bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
para('CSC 4121 — Artificial Intelligence, Fall 2026', size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para('Lecturer: Dr. Fotsing Kuetche', size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

para('CocoaGrade (CutTest AI)', bold=True, size=26, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para('An offline AI tool for grading cocoa beans', size=14, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
para('Project Description and Implementation Plan', bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)

table(
    ['Item', 'Details'],
    [
        ['Group name', '_______________________________'],
        ['Group members (3–5)', '1. ______________________   4. ______________________\n2. ______________________   5. ______________________\n3. ______________________'],
        ['Project title', 'CocoaGrade (CutTest AI): offline photo-based cocoa cut-test grader and advisor'],
        ['Target platform', 'Android phone (primary), laptop/PC (secondary)'],
        ['Date', 'December 2026'],
    ],
    widths=[4.5, 11.5],
)

doc.add_page_break()

# ---------------- 1. PROJECT SUMMARY ----------------
doc.add_heading('1. Project Summary', level=1)
para(
    'CocoaGrade is a phone app that helps farmers and cocoa buyers grade cocoa beans quickly and fairly. '
    'The user takes one photo of cut cocoa beans on a flat surface. The app finds each bean, sorts it into a quality class, '
    'counts the classes, and gives simple advice. The app works fully offline after installation. The AI model runs on the phone, '
    'with no internet connection and no external server. The method copies the standard cocoa "cut test": a person cuts beans in half '
    'and looks inside to judge fermentation and defects. CocoaGrade does the counting and judging with a small image model, '
    'so it is faster, cheaper, and more consistent than the eye.'
)

doc.add_heading('Key facts', level=2)
table(
    ['Question', 'Answer'],
    [
        ['Which crop?', 'Cocoa beans (Theobroma cacao). The cut test is a cocoa grading method.'],
        ['Which problem?', 'Slow, subjective, and costly quality grading of cocoa beans; farmers are underpaid for good beans and cannot prove quality.'],
        ['Who uses it?', 'Smallholder cocoa farmers, farmer groups (GICs), local buyers (pisteurs), cooperatives, and extension agents.'],
        ['What does it do?', 'Counts well-fermented, under-fermented, slaty, mouldy, insect-damaged, and broken beans from one photo; computes percentages; compares with the grade limits; gives advice.'],
        ['Which AI?', 'Small quantized image classifier (MobileNetV3-Small or EfficientNet-Lite0) per bean, plus a simple rule-based advice engine.'],
        ['Model size', 'Target 2–5 MB, INT8 quantized, runs on CPU.'],
        ['Offline?', 'Yes. All work (photo, detection, classification, advice) runs on the device.'],
        ['Main data source', 'Own photos of cut beans from cooperatives, IRAD, IITA, and buyers in cocoa regions, labelled with expert graders.'],
        ['Expected result', 'A working offline app, an evaluated model, a report, and a 10-minute offline demo.'],
    ],
    widths=[4.2, 12.0],
)

# ---------------- 2. PROBLEM ----------------
doc.add_heading('2. The Problem', level=1)
para(
    'Cameroon is one of the largest cocoa producers in the world. Cocoa supports about one million people in the country, '
    'mostly in the Centre, South, Littoral, and South-West regions. Quality decides the price. Well-fermented dry beans '
    'earn more than under-fermented, mouldy, or damaged beans.'
)
para('Today, quality is judged by the cut test:')
bullets([
    'A person takes a sample of beans, cuts each bean in half, and looks at the inside colour and damage.',
    'A rude grader (trainer), buyer, or cooperative agent counts the classes by eye and writes the percentages by hand.',
    'Large buyers control the grading. Farmers rarely see a clear, repeatable number for their own beans.',
])
para('Problems with the current practice:')
bullets([
    'It is slow. Cutting and counting 100–300 beans takes time and needs skill.',
    'It is subjective. Two people can count the same sample and get different results.',
    'It is not uniform. The same farmer can get different grades and prices from different buyers.',
    'It is not available to small farmers. Most have no trained grader, no scale of reference, and no record of their quality.',
    'Good farmers are not rewarded. Without proof of quality, good and bad cocoa sell at similar prices.',
])
para(
    'CocoaGrade does not replace the official grading standard. It gives the farmer and the buyer a fast, cheap, and repeatable '
    'first check, and a clear record of the result.'
)

# ---------------- 3. WHAT THE SYSTEM DOES ----------------
doc.add_heading('3. What the System Does', level=1)
doc.add_heading('How the user uses it', level=2)
bullets([
    ('Step 1 — Prepare the sample. ', 'Take a sample of beans, cut them in half with a knife, and spread the halves cut-side up on a white plate or plain sheet. A template guide on the screen shows how.'),
    ('Step 2 — Take a photo. ', 'Open the app and point the camera at the cut beans. The app checks that the photo is clear, flat, and well lit.'),
    ('Step 3 — Automatic analysis. ', 'The app finds each bean half, classifies it, and counts the classes. It also shows the beans it found so the user can check.'),
    ('Step 4 — Result and advice. ', 'The app shows the class counts and percentages, the estimated grade, and simple advice: for example "dry and turn the beans", "sort out mouldy beans before selling", or "ready for market".'),
    ('Step 5 — Save the record. ', 'The user can save the result with a name, date, and place. Records can be viewed offline and exported later.'),
])

doc.add_heading('Output example (on screen)', level=2)
table(
    ['Quality class', 'Count', 'Share', 'Meaning'],
    [
        ['Well-fermented', '78', '78%', 'Good cocoa; brown interior.'],
        ['Under-fermented', '12', '12%', 'Not fully fermented; purple or partly brown interior.'],
        ['Slaty', '5', '5%', 'Not fermented; grey-blue interior.'],
        ['Mouldy', '2', '2%', 'Mould is visible inside the bean.'],
        ['Insect-damaged', '2', '2%', 'Holes or insect damage inside.'],
        ['Broken / other', '1', '1%', 'Damaged halves that cannot be judged.'],
        ['TOTAL', '100', '100%', 'Estimated grade: Quality grade (advice: finish drying, store dry)'],
    ],
    widths=[3.6, 1.6, 1.6, 9.4],
)

# ---------------- 4. THE AI MODEL ----------------
doc.add_heading('4. The AI Model (in Simple Terms)', level=1)
para(
    'The system is not one model. It is a short chain of steps, and the AI sits in the middle. '
    'This chain is called the pipeline.'
)

doc.add_heading('4.1 Pipeline', level=2)
table(
    ['Step', 'What happens', 'Method / tool'],
    [
        ['1. Photo input', 'User captures the photo in the app.', 'Phone camera, Flutter or native Android'],
        ['2. Photo check', 'Check sharpness, brightness, and bean coverage; ask for a new photo if poor.', 'Simple image checks'],
        ['3. Bean segmentation', 'Find each bean half and separate touching beans. A classical method (colour threshold + watershed) is enough because beans sit on a plain light background.', 'OpenCV, no neural network needed'],
        ['4. Bean crop', 'Cut each bean into a small square image (e.g. 96×96 or 128×128 pixels).', 'Image resizing'],
        ['5. Classification (main AI)', 'A CNN classifies each bean crop into one of the quality classes.', 'MobileNetV3-Small or EfficientNet-Lite0, transfer learning, INT8 quantized'],
        ['6. Counting', 'Count beans per class; compute percentages; apply lower confidence threshold and flag unclear beans for manual review.', 'Plain code'],
        ['7. Advice', 'Compare percentages with the grading limits and output short advice.', 'Rule-based engine (no AI)'],
        ['8. Record', 'Save result, photo, and date locally.', 'SQLite / local file'],
    ],
    widths=[3.2, 8.4, 4.6],
)

doc.add_heading('4.2 Why a CNN and not a simple rule or an external API', level=2)
bullets([
    'The inside colour of a cut bean mixes three factors: fermentation level, bean variety, and light. Simple colour thresholds misjudge many beans. A CNN learns these patterns from labelled photos.',
    'An external API (for example an online vision service) needs internet. The course requires offline operation, so it is not allowed as the core.',
    'A CNN can be made very small and fast, so it fits the memory, storage, and CPU limits of low-cost phones.',
])

doc.add_heading('4.3 Model choices', level=2)
table(
    ['Model', 'Size (INT8, approx.)', 'Why we consider it'],
    [
        ['MobileNetV3-Small', '2–3 MB', 'Very small and fast on CPU; good for low-end phones. First choice.'],
        ['EfficientNet-Lite0', '4–5 MB', 'Slightly better accuracy; still small enough. Compare with MobileNetV3.'],
        ['MobileNetV2', '3–4 MB', 'Well known and stable; useful fallback.'],
    ],
    widths=[4.5, 3.7, 8.0],
)
para(
    'Training starts from ImageNet pre-trained weights (transfer learning). We freeze the early layers and fine-tune on our cocoa bean dataset. '
    'Then we convert the model to TensorFlow Lite (or ONNX if we use a laptop app) and quantize to INT8 to reduce size and speed up inference.'
)

doc.add_heading('4.4 Classes to predict', level=2)
para('Each bean half gets exactly one class:')
table(
    ['Class', 'Visual sign inside the bean'],
    [
        ['Well-fermented', 'Mostly brown, with small cracks; typical good cocoa.'],
        ['Under-fermented', 'Mix of brown and purple; partly fermented.'],
        ['Slaty', 'Grey-blue or slate colour; little or no fermentation.'],
        ['Mouldy', 'White, grey, or black mould visible inside.'],
        ['Insect-damaged', 'Holes, tunnels, or insect remains inside.'],
        ['Broken / unusable', 'Damaged half where the inside cannot be judged.'],
    ],
    widths=[4.2, 12.0],
)
para(
    'Target training data: about 2,000–5,000 labelled bean-half images from 2–3 cooperatives and at least two regions. '
    'Each bean is labelled by an expert grader (or by two graders to check agreement).'
)

doc.add_heading('4.5 Training setup (planned)', level=2)
table(
    ['Item', 'Plan'],
    [
        ['Hardware', 'Free Google Colab or Kaggle GPU for training; our laptops for data handling. No special GPU needed.'],
        ['Framework', 'Python, TensorFlow/Keras (or PyTorch), TensorFlow Lite converter.'],
        ['Augmentation', 'Rotation, brightness, slight blur, crop shifts; helps with phone and lighting differences.'],
        ['Split', 'By sample/photo and by farm, so the test set has unseen beans: about 70% train, 15% validation, 15% test.'],
        ['Class balance', 'Collect more of the rare classes (mouldy, slaty, insect-damaged); use class weights if needed.'],
        ['Training time', 'Minutes to a few hours per experiment on a free GPU.'],
        ['Final model', 'Best small model, quantized, checked again on the test set after quantization.'],
    ],
    widths=[3.2, 13.0],
)

# ---------------- 5. OFFLINE AND RESOURCE DESIGN ----------------
doc.add_heading('5. Offline and Resource Design', level=1)
para('The course requires the system to work after installation with no internet, on modest devices. Our targets:')
table(
    ['Limit', 'Target'],
    [
        ['Devices', 'Android phone with 2 GB RAM and Android 8 or newer; basic Windows laptop (4 GB RAM, CPU only).'],
        ['No internet', 'No network call at any point during use. All models and files are inside the app.'],
        ['App size', 'Under 30 MB total (app + model + libraries). Model alone 2–5 MB.'],
        ['Memory use', 'Under 200 MB RAM during analysis.'],
        ['Speed', 'Photo analysis in under 3 seconds on a low-end phone.'],
        ['Storage', 'Records and results stored locally in a small database; no cloud.'],
        ['Power', 'No GPU needed. Runs on CPU.'],
    ],
    widths=[3.2, 13.0],
)

# ---------------- 6. DATA ----------------
doc.add_heading('6. Data Plan', level=1)
doc.add_heading('6.1 What data we need', level=2)
bullets([
    'Photos of cut bean halves, taken with different phones, lighting, and backgrounds (plain white or light plate).',
    'Labels for each bean half from expert graders (the six classes).',
    'Metadata: region, farm/cooperative, date, phone model, light condition, and the full-100-bean cut-test result for the same sample (to link our counts to the official percentages).',
])

doc.add_heading('6.2 Where to get it in Cameroon', level=2)
table(
    ['Source', 'What they provide'],
    [
        ['IRAD (Nkolbisson, Yaoundé; regional centres)', 'Expert knowledge of cocoa grading, lab space, and contacts with producers; possible source of samples and validation.'],
        ['IITA Cameroon (Yaoundé)', 'Cocoa and post-harvest expertise; farmer networks; advice on data collection.'],
        ['CIRAD researchers working on cocoa in Cameroon', 'Technical guidance on the official cut-test and grading limits.'],
        ['Cooperatives, GICs, and buyers (Telcar Cocoa, OLAM, local pisteurs)', 'Access to bean samples, farmers, and real cut-test sessions in the Centre, South, Littoral, and South-West (Mbalmayo, Ebolowa, Kumba, Mamfe).'],
        ['MINADER regional delegations', 'Official grading standards and extension agents who can help label data.'],
        ['ENSA Yaoundé / University of Dschang', 'Students and staff to help with recording and labelling; lab space.'],
        ['Public data', 'FAOSTAT cocoa production and price data; published cut-test standards (e.g. ISO 2451) for grading limits and advice rules.'],
    ],
    widths=[6.0, 10.2],
)

doc.add_heading('6.3 Data collection procedure', level=2)
bullets([
    'Use KoBoToolbox or ODK on phones to record each sample: photo, metadata, and labels. Both work offline and sync later.',
    'Take a real cut test of 100 beans for each sample. Take photos of the halves on a white plate. Record the expert counts.',
    'Aim for at least 2,000–5,000 labelled bean halves across at least 10–20 samples (more samples = better variety).',
    'Ask for consent from farmers and cooperatives. Explain that photos and results are used for study only. Do not show faces, names, or farm details.',
    'Keep a clear file naming rule (e.g. sampleID_photoID_bean###.jpg) so labels and photos stay linked.',
])

# ---------------- 7. EVALUATION ----------------
doc.add_heading('7. Evaluation Plan', level=1)
para('We will test the system on beans and photos that were not used in training.')
table(
    ['What we measure', 'How'],
    [
        ['Per-bean accuracy and F1 score', 'Compare model class with expert label on the test set; report results per class.'],
        ['Confusion matrix', 'Show which classes get mixed up (e.g. under-fermented vs well-fermented).'],
        ['Sample-level agreement', 'Compare the app\'s percentages with the expert cut-test percentages for the same 100-bean sample. Report mean error in percentage points.'],
        ['Grade agreement', 'Compare the app\'s estimated grade with the expert grade.'],
        ['Repeatability', 'Analyse the same beans twice and compare results; shows the tool is more consistent than the eye.'],
        ['Speed', 'Measure analysis time on low-end and mid-range phones.'],
        ['Offline test', 'Turn off Wi-Fi and mobile data; run the full flow.'],
        ['Failure cases', 'Report bad light, blur, touching beans, rare classes, and wrong backgrounds.'],
        ['Robustness', 'Test with at least 2–3 phone models and two lighting conditions.'],
    ],
    widths=[4.6, 11.6],
)
para(
    'These results, plus the demo, will show that the system solves the problem and does not just look good on paper.'
)

# ---------------- 8. WORK PLAN ----------------
doc.add_heading('8. Work Plan — What We Need to Do', level=1)
para(
    'The plan has 6 phases. Durations are a guide; adjust them to the course deadline. '
    'Each phase ends with a clear output that the group can show the lecturer.'
)
table(
    ['Phase', 'Tasks', 'Output', 'Owner (fill)', 'Time'],
    [
        ['0. Set up', 'Form group of 3–5; agree on name and roles; register the topic early (first-come); send registration to the lecturer; create shared folders and GitHub repo; install tools.', 'Topic registered; group roles fixed.', 'Lead', 'Week 1'],
        ['1. Research and design', 'Read the official cut-test standard (ISO 2451 and national rules); interview 2–3 experts, farmers, or buyers; define classes and grading limits; write the data labelling guide; sketch app screens.', 'Requirements note; labelling guide; screen sketch.', 'All', 'Week 1–2'],
        ['2. Data collection', 'Get permission and access; run cut-test sessions; take photos; label with experts; record metadata in KoBoToolbox; review and clean labels; build train/val/test split by sample.', 'Labelled dataset (2,000–5,000 bean halves); data sheet.', 'Data team', 'Week 2–4'],
        ['3. Model development', 'Train baseline classifier (MobileNetV3-Small); try EfficientNet-Lite0; handle class imbalance; tune; evaluate on validation set; quantize to INT8; re-evaluate.', 'Best model, TFLite file, training and evaluation logs.', 'ML team', 'Week 3–5'],
        ['4. App development', 'Build Android app: camera screen, photo guide, bean segmentation, TFLite inference, results screen, advice screen, history, offline storage. Add laptop version if time allows (optional).', 'Working offline app (APK).', 'App team', 'Week 4–6'],
        ['5. Testing', 'Test on held-out samples with experts; run measurements from Section 7; fix weak spots (bad light, touching beans); check speed on low-end phone; check offline mode strictly.', 'Evaluation report and bug list fixed.', 'Test owner', 'Week 6–7'],
        ['6. Report and demo', 'Write the report (problem, AI method, data, design, results, limits, originality); prepare 10-minute offline demo script; prepare slides and viva answers; test the demo on the exact device and room; package final_project_<GroupName>.zip and email it.', 'Report, slides, demo, final ZIP submitted.', 'All', 'Week 7–8'],
    ],
    widths=[2.4, 7.4, 3.4, 1.6, 1.4],
)

doc.add_heading('Suggested team roles (for 3–5 students)', level=2)
table(
    ['Role', 'Main duty'],
    [
        ['Project lead', 'Plan, contact experts and cooperatives, manage deadlines, send the registration and final email.'],
        ['ML engineer', 'Dataset preparation, model training, quantization, accuracy checks.'],
        ['App developer', 'Android app screens, camera, offline model integration, storage.'],
        ['Data and labelling officer', 'Cut-test sessions, photos, labelling guide, KoBoToolbox records, consent forms.'],
        ['Evaluation and documentation officer', 'Test plan, result tables, report, slides, demo script, viva.'],
    ],
    widths=[5.0, 11.2],
)
para('If the group has 3 students, combine the last two roles. If 5, one student can own the demo and presentation.')

# ---------------- 9. TOOLS AND MATERIALS ----------------
doc.add_heading('9. Tools and Materials', level=1)
table(
    ['Category', 'Items'],
    [
        ['Data collection', '2–3 Android phones, white plates/sheets, cutting knife and board, cocoa bean samples, printed labels, consent forms, KoBoToolbox/ODK.'],
        ['Labelling and data', 'Python (pandas, Pillow), spreadsheet, shared drive, Git repo.'],
        ['Model training', 'Google Colab/Kaggle, TensorFlow/Keras, scikit-learn (metrics), matplotlib (charts).'],
        ['App', 'Flutter (or native Android with Kotlin/Java), TensorFlow Lite runtime (tflite_flutter or LiteRT), OpenCV or simple image processing library, SQLite.'],
        ['Testing', 'Held-out sample set, stopwatch, 2–3 phone models, airplane-mode check.'],
        ['Report', 'Word/LaTeX template, reference manager, slide tool.'],
    ],
    widths=[3.6, 12.6],
)

# ---------------- 10. RISKS ----------------
doc.add_heading('10. Risks and How We Will Handle Them', level=1)
table(
    ['Risk', 'Plan'],
    [
        ['Hard to find enough labelled samples or experts', 'Start access early: IRAD, IITA, cooperatives, and buyers. Use small but clean data first; add more later.'],
        ['Rare classes (mouldy, slaty) have few images', 'Ask for samples with defects; use class weights and augmentation; report limits honestly.'],
        ['Lighting and phone differences hurt accuracy', 'Simple photo guide (white plate, even light, from above); augmentation during training; test on 2–3 phones.'],
        ['Touching or broken beans confuse counting', 'Use plain background and spacing guide; watershed for separation; let the user fix or remove wrong beans on screen.'],
        ['App too slow on low-end phones', 'Quantize to INT8; small input size; test on the cheapest phone available; reduce model if needed.'],
        ['Time runs out before the deadline', 'Freeze a minimum working version by end of Week 5 (photo → counts → result), then improve.'],
        ['Team member drops out', 'Share files in the repo; each role writes short notes; no single point of failure.'],
        ['Originality check (similar topic already taken)', 'Register early; state our specific focus (cut-test grading with bean-level counting and expert-verified data); cite related work but show our own dataset and evaluation.'],
    ],
    widths=[5.6, 10.6],
)

# ---------------- 11. RUBRIC ----------------
doc.add_heading('11. How the Project Meets the Exam Rubric', level=1)
table(
    ['Rubric area (points)', 'How CocoaGrade meets it'],
    [
        ['Problem (6)', 'Real, local problem: slow, subjective cocoa grading. Clear users and current practice.'],
        ['AI approach (8)', 'CNN classifier for bean quality, justified against rules and online APIs; clear pipeline; measured results.'],
        ['Working system (10)', 'Real app with camera, detection, classification, counting, advice, and saved records; tested on real samples.'],
        ['Offline and resource design (7)', 'No network at any time; small quantized model; targets set for size, memory, speed; tested in airplane mode on low-end phone.'],
        ['Evaluation (6)', 'Per-bean accuracy/F1, confusion matrix, sample-level agreement with experts, repeatability, speed, failure cases.'],
        ['Report (4)', 'Clear report with problem, data, method, results, limits, and originality note.'],
        ['Originality (4)', 'Most teams choose leaf disease detection; we do quality grading by cut test, which needs a different pipeline (find beans, classify halves, count, apply rules).'],
        ['Demo and viva (25)', '10-minute offline demo on a phone with real beans; every member can answer questions on their part.'],
    ],
    widths=[4.2, 12.0],
)

# ---------------- 12. DELIVERABLES ----------------
doc.add_heading('12. Deliverables and Submission Checklist', level=1)
bullets([
    'Registration note sent to the lecturer before starting (topic is first-come).',
    'Labelled dataset with a data sheet (source, size, classes, labelling method, consent note).',
    'Training code and evaluation notebook (in the group repo).',
    'Trained model, quantized (TFLite) with reported size.',
    'Android APK that runs offline; optional laptop version.',
    'Evaluation report with tables and charts.',
    'Final project report (PDF and Word/LaTeX source).',
    'Slides for the 10-minute demo and viva.',
    'final_project_<GroupName>.zip sent to kuetche.fotsing@ictuniversity.edu.cm.',
])
para(
    'Deadline note: check the exact date on the course page or ask the lecturer. Submit earlier if possible, '
    'because a fast registration also helps with the peer-vote bonus.',
    italic=True,
)

# ---------------- 13. ORIGINALITY NOTE ----------------
doc.add_heading('13. Originality Note (for the report)', level=1)
para(
    'Many student projects on cocoa use photo-based disease detection (for example black pod or swollen shoot). '
    'CocoaGrade does not detect disease on the tree. It grades the harvested bean through the cut test, the step '
    'that controls the price. This needs a different pipeline: the model must find many small bean halves in one '
    'photo, classify each bean, count classes, and turn counts into a grade and advice. The system is built with '
    'its own labelled data from Cameroonian cocoa, checked by expert graders, and evaluated against real cut-test results. '
    'The idea is simple, useful, and rare in student work.'
)

doc.save('CocoaGrade_Project_Plan.docx')
print('saved')
