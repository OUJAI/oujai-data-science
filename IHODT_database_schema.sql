-- IHODT PostgreSQL schema based on the proposed ERD
-- Demo/synthetic data only. Validate business rules and status values against the SRS.

CREATE TABLE department (
  department_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  code VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE room (
  room_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  department_id INTEGER NOT NULL REFERENCES department(department_id),
  room_number VARCHAR(20) NOT NULL,
  floor INTEGER NOT NULL,
  type VARCHAR(40) NOT NULL,
  UNIQUE (department_id, room_number)
);

CREATE TABLE bed (
  bed_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  room_id INTEGER NOT NULL REFERENCES room(room_id),
  bed_number VARCHAR(20) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'Available'
    CHECK (status IN ('Available','Reserved','Occupied','Unavailable','CLEANING','MAINTENANCE')),
  UNIQUE (room_id, bed_number)
);

CREATE TABLE patient (
  patient_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  display_code VARCHAR(30) NOT NULL UNIQUE,
  age_group VARCHAR(20),
  gender VARCHAR(20)
);

CREATE TABLE visit (
  visit_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  patient_id INTEGER NOT NULL REFERENCES patient(patient_id),
  admission_time TIMESTAMPTZ NOT NULL,
  discharge_time TIMESTAMPTZ,
  status VARCHAR(20) NOT NULL DEFAULT 'Admitted'
    CHECK (status IN ('Admitted','In-Bed','Transferred','Discharged')),
  CHECK (discharge_time IS NULL OR discharge_time >= admission_time)
);

CREATE TABLE bed_reservation (
  reservation_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  visit_id INTEGER NOT NULL REFERENCES visit(visit_id),
  bed_id INTEGER NOT NULL REFERENCES bed(bed_id),
  reserved_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status VARCHAR(20) NOT NULL DEFAULT 'Reserved'
    CHECK (status IN ('Reserved','Fulfilled','Cancelled','Expired'))
);

CREATE TABLE bed_assignment (
  assignment_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  visit_id INTEGER NOT NULL REFERENCES visit(visit_id),
  bed_id INTEGER NOT NULL REFERENCES bed(bed_id),
  start_time TIMESTAMPTZ NOT NULL,
  end_time TIMESTAMPTZ,
  CHECK (end_time IS NULL OR end_time >= start_time)
);

CREATE TABLE patient_transfer (
  transfer_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  visit_id INTEGER NOT NULL REFERENCES visit(visit_id),
  from_bed_id INTEGER REFERENCES bed(bed_id),
  to_bed_id INTEGER REFERENCES bed(bed_id),
  requested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  completed_at TIMESTAMPTZ,
  status VARCHAR(20) NOT NULL DEFAULT 'Requested'
    CHECK (status IN ('Requested','In-Progress','Completed','Cancelled')),
  CHECK (from_bed_id IS DISTINCT FROM to_bed_id),
  CHECK (completed_at IS NULL OR completed_at >= requested_at)
);

CREATE TABLE bed_status_history (
  history_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  bed_id INTEGER NOT NULL REFERENCES bed(bed_id),
  old_status VARCHAR(20),
  new_status VARCHAR(20) NOT NULL
    CHECK (new_status IN ('Available','Reserved','Occupied','Unavailable','CLEANING','MAINTENANCE')),
  changed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE role (
  role_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE app_user (
  user_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  role_id INTEGER NOT NULL REFERENCES role(role_id),
  name VARCHAR(100) NOT NULL,
  email VARCHAR(254) NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE audit_log (
  log_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id INTEGER REFERENCES app_user(user_id),
  action VARCHAR(100) NOT NULL,
  entity_type VARCHAR(80) NOT NULL,
  entity_id BIGINT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE alert (
  alert_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id INTEGER REFERENCES app_user(user_id),
  type VARCHAR(50) NOT NULL,
  message TEXT NOT NULL,
  severity VARCHAR(20) NOT NULL
    CHECK (severity IN ('Low','Medium','High','Critical')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status VARCHAR(20) NOT NULL DEFAULT 'Open'
    CHECK (status IN ('Open','Acknowledged','Resolved','Dismissed'))
);

CREATE INDEX idx_room_department ON room(department_id);
CREATE INDEX idx_bed_room_status ON bed(room_id, status);
CREATE INDEX idx_visit_patient ON visit(patient_id);
CREATE INDEX idx_visit_status_admission ON visit(status, admission_time);
CREATE INDEX idx_reservation_visit ON bed_reservation(visit_id);
CREATE INDEX idx_reservation_bed_status ON bed_reservation(bed_id, status);
CREATE INDEX idx_assignment_visit_period ON bed_assignment(visit_id, start_time);
CREATE INDEX idx_assignment_bed_period ON bed_assignment(bed_id, start_time);
CREATE INDEX idx_transfer_visit_status ON patient_transfer(visit_id, status);
CREATE INDEX idx_bed_history_bed_changed ON bed_status_history(bed_id, changed_at);
CREATE INDEX idx_audit_log_user_created ON audit_log(user_id, created_at);
CREATE INDEX idx_alert_user_status ON alert(user_id, status);
