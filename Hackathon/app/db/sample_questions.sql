-- Sample pack
INSERT INTO assessment_pack (title, description, type, created_by, is_reusable, time_limit_minutes, passing_score)
VALUES ('Fintech Fundamentals', 'Basic fintech concepts and terminology', 'MCQ', 1, TRUE, 30, 70.00)
ON CONFLICT DO NOTHING;

-- Assume the inserted/available pack_id is 1. Adjust if needed.

-- Sample questions
INSERT INTO assessment_questions (pack_id, question_text, question_type, correct_answer, weight, options, explanation, difficulty, category)
VALUES 
(1, 'What does API stand for in the context of financial technology?', 'MCQ', 'Application Programming Interface', 1.0, 
 '{"A": "Application Programming Interface", "B": "Automated Payment Integration", "C": "Advanced Protocol Interface", "D": "Automated Processing Instruction"}', 
 'APIs let systems communicate securely to build integrations and products.', 'Easy', 'Technical Basics'),

(1, 'What is the primary purpose of PSD2 regulation in Europe?', 'MCQ', 'To promote competition and innovation in payment services', 1.0, 
 '{"A": "To standardize payment processing fees", "B": "To promote competition and innovation in payment services", "C": "To require banks to use blockchain technology", "D": "To eliminate cash transactions"}', 
 'PSD2 advances open banking via third‑party access to account data (with consent).', 'Medium', 'Regulations'),

(1, 'What does KYC stand for in banking?', 'MCQ', 'Know Your Customer', 1.0, 
 '{"A": "Know Your Customer", "B": "Key Yield Calculation", "C": "Keep Your Cash", "D": "Key Yearly Compliance"}', 
 'KYC verifies customer identity to reduce AML/CFT risk.', 'Easy', 'Compliance'),

(1, 'What is the primary function of a digital wallet?', 'MCQ', 'To store payment information and facilitate transactions', 1.0, 
 '{"A": "To replace traditional banking", "B": "To store payment information and facilitate transactions", "C": "To generate cryptocurrency", "D": "To provide investment advice"}', 
 'Digital wallets hold instruments and initiate payments securely.', 'Easy', 'Payments'); 