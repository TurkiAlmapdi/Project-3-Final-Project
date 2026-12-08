-- One category can have many expenses. Preserve the original integer cents.
CREATE TABLE IF NOT EXISTS categories (
    category_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS expenses (
    expense_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    expense_date DATE NOT NULL,
    category_id INT UNSIGNED NOT NULL,
    description TEXT NOT NULL,
    amount_cents BIGINT UNSIGNED NOT NULL,
    CONSTRAINT fk_expenses_category FOREIGN KEY (category_id)
        REFERENCES categories(category_id) ON DELETE RESTRICT,
    INDEX idx_expenses_date (expense_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
-- Positive amounts must also be validated in Python for older MAMP MySQL versions.

