
import csv

def load_list(filename):
    if filename == None:
        return []
    with open(filename, "rt") as file_in:
        files = [line.strip() for line in file_in if (line.strip() != "" and not line.startswith("#"))]
    return files


def load_column_from_csv(filename, header_name):
    values = []
    with open(filename, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)

        if header_name not in reader.fieldnames:
            raise ValueError(f"Column '{header_name}' not found in CSV headers: {reader.fieldnames}")

        for row in reader:
            values.append(row[header_name])
    return values
    
import csv

def add_column_to_csv(values, header_name, input_filename, output_filename):
    """Adds a column to an existing CSV and writes to a new file.

    Args:
        values (list): List of values to add as a new column.
        header_name (str): Name of the new column.
        input_filename (str): Source CSV file.
        output_filename (str): Destination CSV file with added column.
    """
    with open(input_filename, mode='r', newline='', encoding='utf-8') as infile:
        reader = csv.reader(infile)
        rows = list(reader)

    # Separate header and data
    header = rows[0]
    data_rows = rows[1:]

    # Check row count
    if len(values) != len(data_rows):
        raise ValueError(
            f"Value count ({len(values)}) does not match row count ({len(data_rows)})"
        )

    # Add the new header
    header.append(header_name)

    # Add values to each row
    for row, val in zip(data_rows, values):
        row.append(val)

    # Write output CSV
    with open(output_filename, mode='w', newline='', encoding='utf-8') as outfile:
        writer = csv.writer(outfile)
        writer.writerow(header)
        writer.writerows(data_rows)
