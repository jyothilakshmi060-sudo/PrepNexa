


def make_question(qtype, level, question, answer, options=None,
                  key_points=None, explanation=None):

    marks = {
        "MCQ": 1,
        "Short Answer": 2,
        "Long Answer": 5
    }

    option_list = [
        {"label": chr(65 + i), "text": option}
        for i, option in enumerate(options or [])
    ]

    correct_option = ""

    if qtype == "MCQ":
        answer_text = answer.lower().strip(" .")

        for option in option_list:
            option_text = option["text"].lower().strip(" .")

            if option_text == answer_text:
                correct_option = option["label"]
                break

    return {
        "question_type": qtype,
        "difficulty": level,
        "question": question,
        "answer": answer,
        "marks": marks.get(qtype, 1),
        "options": option_list,
        "correct_option": correct_option,
        "key_points": key_points or [answer],
        "explanation": explanation or answer
    }



PRACTICE_BANK = {

    "S1": {
        "title": "Class 10 Science - Life Processes",
        "questions": [

            make_question("MCQ", "Easy",
                "Which process is used by green plants to prepare food?",
                "Photosynthesis.",
                ["Photosynthesis", "Respiration", "Transpiration", "Digestion"]),

            make_question("MCQ", "Medium",
                "Which pigment absorbs light energy during photosynthesis?",
                "Chlorophyll.",
                ["Haemoglobin", "Chlorophyll", "Melanin", "Insulin"]),

            make_question("MCQ", "Hard",
                "Which part of the nephron is mainly responsible for filtration of blood?",
                "The glomerulus.",
                ["Collecting duct", "Glomerulus", "Ureter", "Loop of Henle"]),

            make_question("Short Answer", "Easy",
                "What is photosynthesis?",
                "Photosynthesis is the process by which green plants use sunlight, carbon dioxide and water to prepare food and release oxygen."),

            make_question("Short Answer", "Medium",
                "What is the role of saliva in digestion?",
                "Saliva moistens food and contains salivary amylase, which begins the digestion of starch."),

            make_question("Short Answer", "Hard",
                "Why is double circulation important in humans?",
                "Double circulation keeps oxygenated and deoxygenated blood separate. It helps supply oxygen efficiently to the body."),

            make_question("Long Answer", "Easy",
                "Explain the process of nutrition in human beings.",
                "Human nutrition involves ingestion, digestion, absorption, assimilation and egestion. Food is broken down into simpler substances, absorbed in the small intestine and used by body cells.",
                key_points=["Ingestion", "Digestion", "Absorption", "Assimilation", "Egestion"]),

            make_question("Long Answer", "Medium",
                "Explain how the human respiratory system works.",
                "Air enters through the nostrils and passes through the respiratory tract into the lungs. In the alveoli, oxygen enters the blood and carbon dioxide moves from the blood into the alveoli to be exhaled.",
                key_points=["Air passage", "Lungs and alveoli", "Exchange of gases", "Oxygen transport"]),

            make_question("Long Answer", "Hard",
                "Describe the structure and function of a nephron.",
                "A nephron is the functional unit of the kidney. It contains the glomerulus, Bowman's capsule, renal tubule and collecting duct. Blood is filtered in the glomerulus. Useful substances are reabsorbed and wastes are removed in urine.",
                key_points=["Glomerulus", "Bowman's capsule", "Filtration", "Reabsorption", "Urine formation"])

            ,

            make_question("MCQ", "Easy",
                "Which gas is released during photosynthesis?",
                "Oxygen",
                ["Carbon dioxide", "Oxygen", "Nitrogen", "Hydrogen"],
                explanation="During photosynthesis, green plants use carbon dioxide and water to prepare glucose in the presence of sunlight and chlorophyll. Oxygen is released as a by-product."),

            make_question("MCQ", "Medium",
                "Where does the exchange of gases take place in human lungs?",
                "Alveoli",
                ["Trachea", "Bronchi", "Alveoli", "Diaphragm"],
                explanation="Alveoli are tiny balloon-like air sacs in the lungs. Their thin walls and rich blood supply allow oxygen to diffuse into the blood and carbon dioxide to diffuse out."),

            make_question("MCQ", "Hard",
                "Which blood vessel carries oxygenated blood from the lungs to the heart?",
                "Pulmonary vein",
                ["Pulmonary artery", "Pulmonary vein", "Vena cava", "Aorta"],
                explanation="The pulmonary veins carry oxygen-rich blood from the lungs to the left atrium of the heart. This is an exception to the general pattern of veins carrying deoxygenated blood."),

            make_question("Short Answer", "Easy",
                "What is the function of the small intestine?",
                "The small intestine completes the digestion of carbohydrates, proteins and fats. Its inner lining contains numerous finger-like projections called villi, which increase the surface area for absorption. Digested nutrients pass through the villi into the blood and lymph.",
                key_points=["Completes digestion", "Contains villi", "Increases absorption surface area", "Absorbs digested nutrients"]),

            make_question("Short Answer", "Medium",
                "Explain the role of haemoglobin in the human body.",
                "Haemoglobin is an iron-containing respiratory pigment present in red blood cells. It combines with oxygen in the lungs to form oxyhaemoglobin and transports oxygen to body tissues. It also helps transport a portion of carbon dioxide from tissues towards the lungs.",
                key_points=["Present in red blood cells", "Contains iron", "Combines with oxygen", "Transports oxygen to tissues"]),

            make_question("Short Answer", "Hard",
                "How are water and minerals transported in plants?",
                "Water and dissolved minerals are absorbed from the soil by root hairs. They enter the xylem tissue and move upward through the plant. Root pressure and transpiration pull help in this movement, with transpiration pull being an important driving force.",
                key_points=["Absorption by root hairs", "Movement into xylem", "Root pressure", "Transpiration pull"]),

            make_question("Long Answer", "Easy",
                "Explain the process of photosynthesis with its requirements and chemical equation.",
                "Photosynthesis is the process by which green plants prepare carbohydrates from carbon dioxide and water using sunlight and chlorophyll. It mainly takes place in the chloroplasts of green leaves.\n\nThe process involves absorption of light energy by chlorophyll, conversion of light energy into chemical energy, splitting of water molecules and reduction of carbon dioxide to form carbohydrates.\n\nRequirements:\n1. Sunlight provides energy.\n2. Chlorophyll absorbs light energy.\n3. Carbon dioxide enters through stomata.\n4. Water is absorbed by roots and transported to leaves.\n\nThe simplified chemical equation is:\n6CO2 + 6H2O --light and chlorophyll--> C6H12O6 + 6O2.",
                key_points=["Meaning of photosynthesis", "Role of sunlight", "Role of chlorophyll", "Carbon dioxide and water", "Glucose formation", "Release of oxygen"]),

            make_question("Long Answer", "Medium",
                "Describe the pathway of blood circulation through the human heart.",
                "The human heart has four chambers: right atrium, right ventricle, left atrium and left ventricle.\n\n1. Deoxygenated blood from the body enters the right atrium through the vena cava.\n2. It passes into the right ventricle.\n3. The right ventricle pumps it to the lungs through the pulmonary artery.\n4. In the lungs, blood releases carbon dioxide and receives oxygen.\n5. Oxygenated blood returns to the left atrium through the pulmonary veins.\n6. It moves into the left ventricle.\n7. The left ventricle pumps oxygenated blood to the entire body through the aorta.\n\nThis arrangement is called double circulation because blood passes through the heart twice during one complete cycle.",
                key_points=["Four chambers of heart", "Vena cava", "Pulmonary artery", "Gas exchange in lungs", "Pulmonary veins", "Aorta", "Double circulation"]),

            make_question("Long Answer", "Hard",
                "Explain urine formation in the human kidney.",
                "Urine formation takes place in the nephrons, which are the structural and functional units of the kidneys. It involves three major processes.\n\n1. Glomerular filtration: Blood enters the glomerulus under pressure. Water and small dissolved substances are filtered into Bowman's capsule, while blood cells and most proteins remain in the blood.\n\n2. Selective reabsorption: Useful substances such as glucose, amino acids, salts and required amounts of water are reabsorbed from the renal tubule into surrounding blood capillaries.\n\n3. Tubular secretion: Certain additional wastes and excess ions are transferred from the blood into the tubule.\n\nThe remaining fluid forms urine. It passes through collecting ducts into the renal pelvis and then through the ureters to the urinary bladder, where it is stored before removal.",
                key_points=["Nephron", "Glomerular filtration", "Bowman's capsule", "Selective reabsorption", "Tubular secretion", "Urine collection and removal"])

        ]
    },

    "S2": {
        "title": "Class 10 Mathematics - Real Numbers",
        "questions": [

            make_question("MCQ", "Easy",
                "Which of the following is an irrational number?",
                "√2.",
                ["2", "0.5", "√2", "4"]),

            make_question("MCQ", "Medium",
                "The HCF of 12 and 18 is:",
                "6.",
                ["2", "3", "6", "9"]),

            make_question("MCQ", "Hard",
                "If HCF(a, b) = 6 and LCM(a, b) = 72, then the product ab is:",
                "432.",
                ["78", "216", "432", "864"]),

            make_question("Short Answer", "Easy",
                "What are natural numbers?",
                "Natural numbers are counting numbers such as 1, 2, 3, 4 and so on."),

            make_question("Short Answer", "Medium",
                "State the Fundamental Theorem of Arithmetic.",
                "Every composite number can be expressed as a product of prime numbers, and this factorisation is unique apart from the order of the factors."),

            make_question("Short Answer", "Hard",
                "Why does the decimal expansion of a rational number terminate or repeat?",
                "A rational number has a terminating decimal if its simplified denominator contains only the prime factors 2 and 5. Otherwise, its decimal expansion is non-terminating recurring."),

            make_question("Long Answer", "Easy",
                "Explain the difference between rational and irrational numbers.",
                "A rational number can be expressed as p/q, where p and q are integers and q is not zero. An irrational number cannot be expressed in this form. Examples include 1/2 and √2 respectively.",
                key_points=["Rational numbers", "Irrational numbers", "Examples"]),

            make_question("Long Answer", "Medium",
                "Explain how to find the HCF using prime factorisation.",
                "First, express each number as a product of prime factors. Identify the common prime factors with the smallest powers. Multiply these factors to obtain the HCF.",
                key_points=["Prime factorisation", "Common prime factors", "Smallest powers", "Calculate HCF"]),

            make_question("Long Answer", "Hard",
                "Explain the relationship between HCF and LCM of two positive integers.",
                "For two positive integers a and b, the product of their HCF and LCM is equal to the product of the two numbers. Therefore, HCF(a,b) × LCM(a,b) = a × b.",
                key_points=["HCF", "LCM", "Product relationship", "Formula"])
                            ,

            make_question("MCQ", "Easy",
                "Which of the following is a rational number?",
                "3/4",
                ["√2", "π", "3/4", "√5"],
                explanation="A rational number can be expressed in the form p/q, where p and q are integers and q is not zero. Since 3/4 is a ratio of two integers, it is rational."),

            make_question("MCQ", "Medium",
                "What is the HCF of 96 and 404?",
                "4",
                ["2", "4", "8", "12"],
                explanation="Using Euclid's division algorithm: 404 = 96 × 4 + 20; 96 = 20 × 4 + 16; 20 = 16 × 1 + 4; 16 = 4 × 4 + 0. Therefore, the HCF is 4."),

            make_question("MCQ", "Hard",
                "If the HCF of two numbers is 12 and their product is 4320, what is their LCM?",
                "360",
                ["180", "240", "360", "420"],
                explanation="For two positive integers, HCF × LCM = Product of the numbers. Therefore, LCM = 4320 ÷ 12 = 360."),

            make_question("Short Answer", "Easy",
                "Define a rational number with two examples.",
                "A rational number is a number that can be expressed in the form p/q, where p and q are integers and q is not equal to zero. Examples include 2/3 and -5/7. Integers and terminating decimals are also rational numbers.",
                key_points=["Can be written as p/q", "p and q are integers", "q is not zero", "Examples: 2/3 and -5/7"]),

            make_question("Short Answer", "Medium",
                "Explain why the decimal expansion of 13/125 is terminating.",
                "The denominator 125 can be expressed as 5³. A rational number has a terminating decimal expansion when its denominator in the simplest form contains only the prime factors 2 and/or 5. Therefore, 13/125 has a terminating decimal expansion. Its value is 0.104.",
                key_points=["Denominator is 125", "125 = 5³", "Only prime factor is 5", "Decimal expansion is 0.104"]),

            make_question("Short Answer", "Hard",
                "State Euclid's division lemma and explain its terms.",
                "Euclid's division lemma states that for any two positive integers a and b, there exist unique integers q and r such that a = bq + r, where 0 ≤ r < b. Here, a is the dividend, b is the divisor, q is the quotient and r is the remainder.",
                key_points=["a = bq + r", "a and b are positive integers", "q is quotient", "r is remainder", "0 ≤ r < b"]),

            make_question("Long Answer", "Easy",
                "Explain the difference between rational and irrational numbers with examples.",
                "Rational numbers are numbers that can be expressed in the form p/q, where p and q are integers and q is not zero. Examples are 1/2, -3/4 and 5.\n\nIrrational numbers cannot be expressed as a ratio of two integers. Their decimal expansions are non-terminating and non-repeating. Examples include √2, √3 and π.\n\nDifferences:\n1. Rational numbers have terminating or repeating decimal expansions.\n2. Irrational numbers have non-terminating, non-repeating decimal expansions.\n3. Both types of numbers belong to the real number system.",
                key_points=["Definition of rational numbers", "Definition of irrational numbers", "Examples of both", "Decimal expansion differences", "Real number system"]),

            make_question("Long Answer", "Medium",
                "Find the HCF of 135 and 225 using Euclid's division algorithm.",
                "Step 1: Divide the larger number by the smaller number.\n225 = 135 × 1 + 90\n\nStep 2: Divide the previous divisor by the remainder.\n135 = 90 × 1 + 45\n\nStep 3: Divide again.\n90 = 45 × 2 + 0\n\nWhen the remainder becomes zero, the last non-zero remainder is the HCF.\n\nTherefore, HCF(135, 225) = 45.",
                key_points=["First division: 225 = 135 × 1 + 90", "Second division: 135 = 90 × 1 + 45", "Third division: 90 = 45 × 2", "HCF = 45"]),

            make_question("Long Answer", "Hard",
                "Prove that √5 is an irrational number.",
                "Assume that √5 is rational. Then it can be written as √5 = a/b, where a and b are coprime integers and b is not zero.\n\nSquaring both sides:\n5 = a²/b²\n\nTherefore, a² = 5b².\nThis means that 5 divides a². Since 5 is a prime number, 5 also divides a. Let a = 5k for some integer k.\n\nSubstituting:\n25k² = 5b²\nb² = 5k²\n\nThus, 5 divides b², so 5 also divides b.\n\nTherefore, 5 divides both a and b. This contradicts the assumption that a and b are coprime.\n\nHence, √5 is irrational.",
                key_points=["Assume √5 is rational", "Write √5 = a/b in lowest terms", "Obtain a² = 5b²", "Show that 5 divides a and b", "Contradiction to coprime assumption", "Conclude √5 is irrational"])
        ]
    },

    "P1": {
        "title": "PU College Physics - Current Electricity",
        "questions": [

            make_question("MCQ", "Easy",
                "What is the SI unit of electric current?",
                "Ampere.",
                ["Volt", "Ampere", "Ohm", "Watt"]),

            make_question("MCQ", "Medium",
                "According to Ohm's law, at constant temperature:",
                "V = IR.",
                ["V = IR", "P = VI", "R = VI", "I = VR"]),

            make_question("MCQ", "Hard",
                "If the resistance is doubled while voltage remains constant, the current becomes:",
                "Half its original value.",
                ["Double", "Half", "Four times", "Unchanged"]),

            make_question("Short Answer", "Easy",
                "Define electric current.",
                "Electric current is the rate of flow of electric charge through a conductor. Its SI unit is ampere."),

            make_question("Short Answer", "Medium",
                "State Ohm's law.",
                "Ohm's law states that the current through a conductor is directly proportional to the potential difference across it, provided temperature and other physical conditions remain constant."),

            make_question("Short Answer", "Hard",
                "Why are resistors connected in parallel in household circuits?",
                "Parallel connections allow each appliance to receive the same voltage and operate independently. Failure of one appliance does not stop the others."),

            make_question("Long Answer", "Easy",
                "Explain the factors affecting the resistance of a conductor.",
                "Resistance depends on the length, cross-sectional area, material and temperature of a conductor. Resistance increases with length and decreases with cross-sectional area.",
                key_points=["Length", "Area of cross-section", "Material", "Temperature"]),

            make_question("Long Answer", "Medium",
                "Derive the equivalent resistance of resistors connected in series.",
                "In a series circuit, the same current flows through every resistor. The total voltage is the sum of individual voltage drops. Using Ohm's law, the equivalent resistance is R = R1 + R2 + R3.",
                key_points=["Same current", "Voltage addition", "Ohm's law", "Equivalent resistance"]),

            make_question("Long Answer", "Hard",
                "Explain the equivalent resistance of resistors connected in parallel.",
                "In a parallel circuit, the potential difference across each resistor is the same. The total current is the sum of branch currents. Applying Ohm's law gives 1/R = 1/R1 + 1/R2 + 1/R3.",
                key_points=["Same voltage", "Current division", "Ohm's law", "Reciprocal resistance formula"])
                            ,

            make_question("MCQ", "Easy",
                "What is the SI unit of electric current?",
                "Ampere",
                ["Volt", "Ohm", "Ampere", "Watt"],
                explanation="Electric current is the rate of flow of electric charge. Its SI unit is ampere (A). One ampere is equal to one coulomb of charge flowing per second."),

            make_question("MCQ", "Medium",
                "According to Ohm's law, what is the relationship between voltage, current and resistance?",
                "V = IR",
                ["V = I/R", "V = IR", "I = VR", "R = VI"],
                explanation="Ohm's law states that the potential difference across a conductor is directly proportional to the current through it, provided temperature and other physical conditions remain constant. The equation is V = IR."),

            make_question("MCQ", "Hard",
                "A 6 Ω resistor is connected to a 12 V battery. What current flows through it?",
                "2 A",
                ["0.5 A", "1 A", "2 A", "6 A"],
                explanation="Using Ohm's law, I = V/R. Substituting V = 12 V and R = 6 Ω gives I = 12/6 = 2 A."),

            make_question("Short Answer", "Easy",
                "Define electric current and write its SI unit.",
                "Electric current is the rate of flow of electric charge through a conductor. It is represented by the symbol I. Its SI unit is ampere (A). The relation is I = Q/t, where Q is the charge and t is the time.",
                key_points=["Rate of flow of electric charge", "Symbol is I", "SI unit is ampere", "I = Q/t"]),

            make_question("Short Answer", "Medium",
                "State Ohm's law and write its mathematical expression.",
                "Ohm's law states that the current flowing through a conductor is directly proportional to the potential difference across its ends, provided temperature and other physical conditions remain constant.\n\nMathematically, V ∝ I, therefore V = IR, where V is potential difference, I is current and R is resistance.",
                key_points=["Current is directly proportional to voltage", "Temperature remains constant", "V ∝ I", "V = IR"]),

            make_question("Short Answer", "Hard",
                "Explain the difference between series and parallel combinations of resistors.",
                "In a series combination, resistors are connected one after another in a single path. The same current flows through every resistor, and the equivalent resistance is the sum of individual resistances: R = R1 + R2 + R3.\n\nIn a parallel combination, resistors are connected across the same two points. The potential difference across each resistor is the same, and the reciprocal of equivalent resistance is the sum of reciprocals: 1/R = 1/R1 + 1/R2 + 1/R3.",
                key_points=["Series: single path", "Same current in series", "Parallel: multiple paths", "Same voltage in parallel", "Correct equivalent resistance formulas"]),

            make_question("Long Answer", "Easy",
                "Explain electric resistance and the factors affecting it.",
                "Electric resistance is the opposition offered by a conductor to the flow of electric current. It is represented by R and measured in ohms (Ω).\n\nThe resistance of a uniform conductor depends on:\n1. Length: Resistance increases with an increase in length.\n2. Area of cross-section: Resistance decreases when the area increases.\n3. Nature of material: Different materials have different resistivities.\n4. Temperature: Resistance changes with temperature depending on the material.\n\nThe relation is R = ρL/A, where ρ is resistivity, L is length and A is the cross-sectional area.",
                key_points=["Definition of resistance", "SI unit is ohm", "Effect of length", "Effect of area", "Effect of material", "Effect of temperature", "R = ρL/A"]),

            make_question("Long Answer", "Medium",
                "Derive the expression for equivalent resistance of three resistors connected in series.",
                "Consider three resistors R1, R2 and R3 connected in series with a battery.\n\nIn a series circuit, the same current I flows through all three resistors.\n\nLet the potential differences be V1, V2 and V3. The total potential difference is:\nV = V1 + V2 + V3\n\nUsing Ohm's law:\nIR = IR1 + IR2 + IR3\n\nDividing both sides by I:\nR = R1 + R2 + R3\n\nTherefore, the equivalent resistance of resistors connected in series is the sum of their individual resistances.",
                key_points=["Same current flows through all resistors", "Total voltage is sum of individual voltages", "Apply Ohm's law", "Derive R = R1 + R2 + R3"]),

            make_question("Long Answer", "Hard",
                "Derive the expression for equivalent resistance of three resistors connected in parallel.",
                "Consider three resistors R1, R2 and R3 connected in parallel across a potential difference V.\n\nThe potential difference across each resistor is the same. Let the total current be I and branch currents be I1, I2 and I3.\n\nUsing the current division:\nI = I1 + I2 + I3\n\nApplying Ohm's law:\nV/R = V/R1 + V/R2 + V/R3\n\nDividing by V:\n1/R = 1/R1 + 1/R2 + 1/R3\n\nTherefore, the reciprocal of the equivalent resistance is equal to the sum of the reciprocals of the individual resistances.",
                key_points=["Same potential difference across each resistor", "Total current is sum of branch currents", "Apply Ohm's law", "Derive 1/R = 1/R1 + 1/R2 + 1/R3"])
        ]
    },

    "E1": {
        "title": "Engineering - Data Structures",
        "questions": [

            make_question("MCQ", "Easy",
                "Which data structure follows the LIFO principle?",
                "Stack.",
                ["Queue", "Stack", "Linked List", "Tree"]),

            make_question("MCQ", "Medium",
                "Which data structure follows the FIFO principle?",
                "Queue.",
                ["Stack", "Tree", "Queue", "Graph"]),

            make_question("MCQ", "Hard",
                "What is the time complexity of binary search on a sorted array?",
                "O(log n).",
                ["O(n)", "O(n²)", "O(log n)", "O(1)"]),

            make_question("Short Answer", "Easy",
                "What is a data structure?",
                "A data structure is a method of organising and storing data so that it can be accessed and modified efficiently."),

            make_question("Short Answer", "Medium",
                "Differentiate between a stack and a queue.",
                "A stack follows Last In First Out (LIFO), whereas a queue follows First In First Out (FIFO)."),

            make_question("Short Answer", "Hard",
                "What is the advantage of a linked list over a fixed-size array?",
                "A linked list can grow or shrink dynamically. It also allows insertion and deletion without shifting all subsequent elements."),

            make_question("Long Answer", "Easy",
                "Explain the basic operations of a stack.",
                "A stack is a linear data structure that follows LIFO. Its main operations are push to insert an element, pop to remove the top element and peek to view the top element.",
                key_points=["LIFO principle", "Push", "Pop", "Peek"]),

            make_question("Long Answer", "Medium",
                "Explain the structure and working of a singly linked list.",
                "A singly linked list consists of nodes. Each node stores data and a pointer to the next node. The first node is accessed through the head pointer, and the last node points to NULL.",
                key_points=["Node", "Data field", "Next pointer", "Head pointer", "NULL"]),

            make_question("Long Answer", "Hard",
                "Explain binary search and analyse its time complexity.",
                "Binary search works on sorted data. It compares the target with the middle element and repeatedly eliminates half of the remaining search space. Its time complexity is O(log n).",
                key_points=["Sorted input", "Middle element", "Divide search space", "O(log n) time complexity"])
                            ,

            make_question("MCQ", "Easy",
                "Which data structure follows the Last In First Out (LIFO) principle?",
                "Stack",
                ["Queue", "Stack", "Linked List", "Tree"],
                explanation="A stack follows the Last In First Out (LIFO) principle. The element inserted last is the first one to be removed. Insertion and deletion take place at the top of the stack."),

            make_question("MCQ", "Medium",
                "Which operation is used to insert an element into a queue?",
                "Enqueue",
                ["Push", "Pop", "Enqueue", "Dequeue"],
                explanation="Enqueue is the operation used to insert an element at the rear of a queue. Dequeue removes an element from the front."),

            make_question("MCQ", "Hard",
                "What is the time complexity of binary search on a sorted array?",
                "O(log n)",
                ["O(1)", "O(n)", "O(log n)", "O(n²)"],
                explanation="Binary search repeatedly divides the search interval into two halves. Therefore, the number of comparisons grows logarithmically with the number of elements, giving O(log n) time complexity."),

            make_question("Short Answer", "Easy",
                "Define a data structure and give two examples.",
                "A data structure is a way of organizing and storing data in a computer so that it can be accessed and modified efficiently. Examples include arrays, linked lists, stacks, queues and trees.",
                key_points=["Organizes and stores data", "Supports efficient access and modification", "Examples: arrays and linked lists"]),

            make_question("Short Answer", "Medium",
                "Differentiate between stack and queue.",
                "A stack follows the Last In First Out (LIFO) principle, meaning the last inserted element is removed first. Insertion and deletion take place at the top.\n\nA queue follows the First In First Out (FIFO) principle, meaning the first inserted element is removed first. Insertion takes place at the rear and deletion at the front.",
                key_points=["Stack follows LIFO", "Queue follows FIFO", "Stack uses push and pop", "Queue uses enqueue and dequeue", "Different insertion and deletion positions"]),

            make_question("Short Answer", "Hard",
                "What is a linked list? Explain its basic structure.",
                "A linked list is a linear data structure consisting of nodes connected through links or pointers. Each node contains two main parts: a data field that stores the value and a link field that stores the address of the next node. In a singly linked list, the last node points to NULL.",
                key_points=["Collection of nodes", "Data field", "Link or pointer field", "Nodes are connected", "Last node points to NULL in a singly linked list"]),

            make_question("Long Answer", "Easy",
                "Explain the different types of data structures with examples.",
                "Data structures are commonly classified into primitive and non-primitive data structures.\n\n1. Primitive data structures: Basic data types provided by programming languages, such as integers, characters, floats and booleans.\n\n2. Non-primitive data structures: More complex structures used to organize collections of data. These are further classified into:\n\n(a) Linear data structures: Elements are arranged sequentially. Examples include arrays, linked lists, stacks and queues.\n\n(b) Non-linear data structures: Elements are arranged hierarchically or as networks. Examples include trees and graphs.\n\nThe choice of data structure depends on the type of data and the operations that need to be performed.",
                key_points=["Primitive data structures", "Non-primitive data structures", "Linear structures and examples", "Non-linear structures and examples", "Suitable applications"]),

            make_question("Long Answer", "Medium",
                "Explain stack operations with suitable examples.",
                "A stack is a linear data structure that follows the Last In First Out (LIFO) principle. All insertion and deletion operations take place at one end called the top.\n\nMain operations:\n1. Push: Inserts a new element at the top of the stack.\n2. Pop: Removes the top element from the stack.\n3. Peek or Top: Displays the top element without removing it.\n4. isEmpty: Checks whether the stack contains no elements.\n\nExample:\nIf we push 10, 20 and 30 into an empty stack, the stack becomes [10, 20, 30], with 30 at the top. A pop operation removes 30 first.\n\nStack applications include function calls, expression evaluation, undo operations and backtracking.",
                key_points=["LIFO principle", "Push operation", "Pop operation", "Peek operation", "isEmpty operation", "Example showing insertion and deletion", "Applications of stack"]),

            make_question("Long Answer", "Hard",
                "Explain binary search with an algorithm and time complexity.",
                "Binary search is an efficient searching technique used on a sorted array. It repeatedly divides the search interval into two halves until the required element is found or the interval becomes empty.\n\nAlgorithm:\n1. Set low = 0 and high = n - 1.\n2. Calculate mid = (low + high) // 2.\n3. If array[mid] equals the search key, return mid.\n4. If the key is smaller than array[mid], set high = mid - 1.\n5. Otherwise, set low = mid + 1.\n6. Repeat while low is less than or equal to high.\n7. If the element is not found, report that it is absent.\n\nTime complexity:\nBest case: O(1), when the middle element is the required element.\nAverage case: O(log n).\nWorst case: O(log n).\n\nBinary search requires the input elements to be sorted.",
                key_points=["Works on sorted arrays", "Divide search interval into halves", "Calculate middle position", "Compare key with middle element", "Update low or high", "Best case O(1)", "Average and worst case O(log n)"])
        ]
    }
}


def get_practice_topics():
    return [
        {"number": key, "title": value["title"]}
        for key, value in PRACTICE_BANK.items()
    ]


def get_practice_questions(topic_number, question_type="All",
                           difficulty="All", count=50):
    topic = PRACTICE_BANK.get(str(topic_number))

    if not topic:
        return []

    questions = topic["questions"]

    if question_type != "All":
        questions = [
            q for q in questions
            if q["question_type"] == question_type
        ]

    if difficulty != "All":
        questions = [
            q for q in questions
            if q["difficulty"] == difficulty
        ]

    try:
        count = max(1, min(int(count), 50))
    except (TypeError, ValueError):
        count = 10

    return [
    dict(q, topic=topic["title"])
    for q in questions
]