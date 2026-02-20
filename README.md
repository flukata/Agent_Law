# Historical Court – ระบบ Multi-Agent ด้วย Google ADK
1. ภาพรวมของโครงงาน (Project Overview)

โครงงาน Historical Court เป็นระบบ Multi-Agent ที่พัฒนาด้วย Google ADK เพื่อจำลอง “ศาลประวัติศาสตร์” สำหรับวิเคราะห์บุคคลหรือเหตุการณ์ทางประวัติศาสตร์จากมุมมองที่แตกต่างกัน

ระบบจะแบ่งการวิเคราะห์ออกเป็น 2 ฝั่ง ได้แก่:
	•	ฝั่งด้านบวก (ความสำเร็จ / ผลงาน)
	•	ฝั่งด้านลบ (ข้อโต้แย้ง / ความผิดพลาด / ข้อวิจารณ์)

โดยข้อมูลจะถูกสืบค้นจาก Wikipedia และสรุปออกมาเป็นรายงานเชิงเปรียบเทียบที่เป็นกลาง พร้อมบันทึกเป็นไฟล์ .txt
2. BBC โครงสร้างและหน้าที่ของ Agent

2.1 Root Agent – ขั้นตอน Inquiry

หน้าที่:
	•	รับชื่อบุคคลหรือเหตุการณ์จากผู้ใช้
	•	บันทึกลงใน Session State ด้วย key ชื่อ topic
	•	ส่งต่อการทำงานไปยังระบบ Historical Court

State ที่ใช้:
	•	topic

⸻

2.2 Admirer Agent – ฝั่งด้านบวก (ทำงานแบบขนาน)

หน้าที่:
	•	ค้นหาเฉพาะข้อมูลด้านบวก
	•	ใช้เครื่องมือ Wikipedia
	•	สรุปข้อมูลและบันทึกลงใน state

กลยุทธ์การค้นหา:
	•	{topic} achievements
	•	{topic} reforms
	•	{topic} legacy
	•	{topic} positive impact

State ที่ใช้:
	•	pos_data

⸻

2.3 Critic Agent – ฝั่งด้านลบ (ทำงานแบบขนาน)

หน้าที่:
	•	ค้นหาเฉพาะข้อมูลด้านลบหรือข้อโต้แย้ง
	•	ใช้เครื่องมือ Wikipedia
	•	สรุปข้อมูลและบันทึกลงใน state

กลยุทธ์การค้นหา:
	•	{topic} controversy
	•	{topic} criticism
	•	{topic} failures
	•	{topic} war crimes

State ที่ใช้:
	•	neg_data

⸻

2.4 Judge Agent – ควบคุมการวนลูป (Loop Control)

หน้าที่:
	•	ตรวจสอบข้อมูลใน pos_data และ neg_data
	•	ประเมินว่าข้อมูลทั้งสองฝั่งมีความสมดุลหรือไม่
	•	หากข้อมูลด้านใดด้านหนึ่งยังไม่เพียงพอ → ให้ระบบวนลูปค้นหาใหม่
	•	หากข้อมูลครบถ้วนและสมดุล → เรียกใช้ exit_loop tool เพื่อจบลูป

ข้อกำหนดสำคัญ:
การจบการทำงานของ Loop จะต้องใช้ exit_loop tool เท่านั้น
ห้ามใช้ Prompt เพื่อจบการทำงาน

⸻

2.5 Verdict Writer – สรุปคำตัดสิน

หน้าที่:
	•	สร้างรายงานเชิงเปรียบเทียบอย่างเป็นกลาง
	•	โครงสร้างรายงานประกอบด้วย:

			Case: [หัวข้อ]
			Positive Contributions:
			...
			Criticisms & Controversies:
			...
			Balanced Historical Assessment:
			...

 •	บันทึกไฟล์เป็น .txt
	•	ชื่อไฟล์ = ชื่อหัวข้อ
	•	เก็บในโฟลเดอร์ historical_court_reports/

3. การปฏิบัติตามข้อกำหนดทางเทคนิค (Technical Constraints)

3.1 Wiki Research แบบแยกกิ่ง (Branching)

ระบบบังคับให้แต่ละ Agent เติมคำค้นหาเพิ่มเติม เช่น:
	•	ฝั่งบวก → achievements, reforms
	•	ฝั่งลบ → controversy, criticism

เพื่อให้ได้ข้อมูลเฉพาะมุมมองของตนเอง

⸻

3.2 การจัดการ Session State

ระบบใช้ Session State แยก key อย่างชัดเจน:
Key              ความหมาย
topic.           หัวข้อที่วิเคราะห์
pos_data.        ข้อมูลด้านบวก
neg_data.        ข้อมูลด้านลบ

มีการใช้ templating ใน instruction เพื่อส่งต่อบริบทระหว่าง Agent:

	{ topic? }
	{ pos_data? }
	{ neg_data? }

3.3 การควบคุม Loop

ระบบใช้ LoopAgent และให้ Judge เป็นผู้ควบคุม

การจบ Loop ต้องเรียก:

	exit_loop

เท่านั้นไม่มีการใช้ข้อความสั่งให้จบงาน


4.สรุป

โครงงาน Historical Court แสดงให้เห็นถึงการประยุกต์ใช้ Multi-Agent Architecture ในการวิเคราะห์ประเด็นทางประวัติศาสตร์จากหลายมุมมอง โดยปฏิบัติตามข้อกำหนดทางเทคนิคอย่างครบถ้วน ได้แก่:
	•	การแยก Branch ในการค้นหา
	•	การจัดการ State อย่างชัดเจน
	•	การใช้ exit_loop ควบคุมการทำงาน
	•	การสร้างรายงานผลลัพธ์ที่เป็นกลาง


# โครงสร้างหลัก

	root_agent
	  → historical_court (SequentialAgent)
	      → trial_loop (LoopAgent)
	          → investigation_team (ParallelAgent)
	              → admirer (ข้อมูลด้านบวก)
	              → critic (ข้อมูลด้านลบ)
	          → judge (ตรวจความสมดุล)
	      → verdict_writer (เขียนรายงาน)

ลำดับการทำงาน
1.root_agent
	รับหัวข้อจากผู้ใช้
	เก็บใน state: topic

2.investigation_team (Parallel)
	admirer ค้นหา {topic} achievements / reforms / legacy positive → เก็บใน pos_data
	critic ค้นหา {topic} controversy / criticism / failures → เก็บใน neg_data

3.judge
	ตรวจว่า pos_data และ neg_data มีอย่างน้อย 3 ประเด็นต่อฝั่ง
	ถ้าไม่พอ → วน Loop ต่อ
	ถ้าสมดุล → เรียก exit_loop

4.verdict_writer
	เขียนรายงานแบบเป็นกลาง
	ใช้ข้อมูลจาก pos_data และ neg_data
	บันทึกไฟล์ด้วย write_file
