import json
import csv


def convert_json_to_csv(json_path='./generated.json', csv_path='./generated.csv'):
    """Convert a JSON list of dictionaries to CSV at the supplied paths.

    The first row's key order defines the header, and each row uses its values
    in that same insertion order. Re-reading the input on every call keeps runs
    independent; the default paths preserve the original command-line behavior.
    """
    with open(json_path) as json_file:
        jsondata = json.load(json_file)

    with open(csv_path, 'w', newline='') as data_file:
        csv_writer = csv.writer(data_file)
        count = 0
        for data in jsondata:
            if count == 0:
                header = data.keys()
                csv_writer.writerow(header)
                count += 1
            csv_writer.writerow(data.values())


def main():
    convert_json_to_csv()


if __name__ == '__main__':
    main()
