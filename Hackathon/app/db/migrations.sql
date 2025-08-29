-- Assessment attempt tracking
CREATE TABLE IF NOT EXISTS assessment_attempt (
	attempt_id SERIAL PRIMARY KEY,
	application_id INT NOT NULL REFERENCES application(application_id) ON DELETE CASCADE,
	pack_id INT NOT NULL REFERENCES assessment_pack(pack_id) ON DELETE CASCADE,
	started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
	completed_at TIMESTAMP,
	score NUMERIC(5,2) DEFAULT 0,
	status VARCHAR(20) CHECK (status IN ('in_progress', 'completed', 'expired')) DEFAULT 'in_progress'
);

-- Assessment answers tracking
CREATE TABLE IF NOT EXISTS assessment_answer (
	answer_id SERIAL PRIMARY KEY,
	attempt_id INT NOT NULL REFERENCES assessment_attempt(attempt_id) ON DELETE CASCADE,
	question_id INT NOT NULL REFERENCES assessment_questions(question_id) ON DELETE CASCADE,
	answer_text TEXT,
	is_correct BOOLEAN,
	score NUMERIC(5,2) DEFAULT 0
);

-- Optional: enhance assessment_pack
ALTER TABLE assessment_pack ADD COLUMN IF NOT EXISTS time_limit_minutes INT DEFAULT 30;
ALTER TABLE assessment_pack ADD COLUMN IF NOT EXISTS passing_score NUMERIC(5,2) DEFAULT 70.00;

-- Optional: enhance assessment_questions
ALTER TABLE assessment_questions ADD COLUMN IF NOT EXISTS options JSONB;
ALTER TABLE assessment_questions ADD COLUMN IF NOT EXISTS explanation TEXT;
ALTER TABLE assessment_questions ADD COLUMN IF NOT EXISTS difficulty VARCHAR(20) CHECK (difficulty IN ('Easy', 'Medium', 'Hard')) DEFAULT 'Medium';
ALTER TABLE assessment_questions ADD COLUMN IF NOT EXISTS category VARCHAR(100) DEFAULT 'General Fintech'; 