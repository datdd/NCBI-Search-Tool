import os
import re
import argparse
import csv
from Bio import Entrez

# Luôn khai báo email khi sử dụng Entrez. Sẽ được set trong main() từ tham số dòng lệnh
# Entrez.email = "ngohanhhus@gmail.com"

def load_gene_patterns(file_path):
    """Đọc danh sách gene từ file và tạo regex pattern."""
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            genes = [line.strip() for line in f if line.strip()]
        if genes:
            # Tạo regex pattern: (nd2|cox1|...) với ignore case
            pattern = re.compile(f"({'|'.join(re.escape(g) for g in genes)})", re.IGNORECASE)
            print(f"Filter gene pattern: {pattern.pattern}")
            return pattern
        else:
            print(f"File {file_path} rỗng, sẽ không lọc theo gene.")
            return None
    else:
        print(f"Không tìm thấy file {file_path}, sẽ không lọc theo gene.")
        return None

def search_nuccore(term):
    """Tìm kiếm trên nuccore và trả về (count, webenv, query_key)."""
    print(f"--- Đang tìm kiếm các chuỗi cho: {term} ---")
    try:
        search_handle = Entrez.esearch(db="nuccore", term=term, usehistory="y")
        search_results = Entrez.read(search_handle)
        search_handle.close()
        
        count = int(search_results["Count"])
        webenv = search_results["WebEnv"]
        query_key = search_results["QueryKey"]
        print(f"Tổng số kết quả tìm thấy trên NCBI: {count}")
        return count, webenv, query_key
    except Exception as e:
        print(f"Lỗi khi tìm kiếm: {e}")
        return 0, None, None

def fetch_batch(webenv, query_key, start, batch_size):
    """Tải một batch các bản ghi từ NCBI."""
    try:
        fetch_handle = Entrez.efetch(db="nuccore", rettype="gb", retmode="xml",
                                     retstart=start, retmax=batch_size,
                                     webenv=webenv, query_key=query_key)
        records = Entrez.read(fetch_handle)
        fetch_handle.close()
        return records
    except Exception as e:
        print(f"Lỗi khi tải batch bắt đầu từ {start}: {e}")
        return []

def extract_record_details(record):
    """Trích xuất thông tin chi tiết từ một bản ghi."""
    details = {}
    details['accession'] = record.get('GBSeq_primary-accession', 'N/A')
    details['title'] = record.get('GBSeq_definition', 'N/A')
    details['length'] = record.get('GBSeq_length', 'N/A')
    details['update_date'] = record.get('GBSeq_update-date', 'N/A')
    
    details['authors'] = "N/A"
    details['journal'] = "N/A"
    
    if 'GBSeq_references' in record and record['GBSeq_references']:
        first_ref = record['GBSeq_references'][0]
        if 'GBReference_authors' in first_ref:
            details['authors'] = ", ".join(first_ref['GBReference_authors'])
        details['journal'] = first_ref.get('GBReference_journal', 'N/A')
        
    return details

def stream_records(webenv, query_key, count, batch_size):
    """Generator trả về từng bản ghi một từ NCBI."""
    for start in range(0, count, batch_size):
        end = min(count, start + batch_size)
        print(f"\nĐang tải các bản ghi {start+1} đến {end}...")
        
        try:
            fetch_handle = Entrez.efetch(db="nuccore", rettype="gb", retmode="xml",
                                         retstart=start, retmax=batch_size,
                                         webenv=webenv, query_key=query_key)
            records = Entrez.read(fetch_handle)
            fetch_handle.close()
            
            for record in records:
                yield record
                
        except Exception as e:
            print(f"Lỗi khi tải batch {start+1}-{end}: {e}")
            # Có thể quyết định dừng hoặc tiếp tục tùy theo yêu cầu
            # Ở đây ta yield None hoặc raise để xử lý ở ngoài nếu cần thiết
            pass


def parse_arguments():
    """Phân tích các tham số dòng lệnh."""
    parser = argparse.ArgumentParser(description="Tìm kiếm trên NCBI và xuất ra CSV.")
    parser.add_argument("--term", type=str, default="cyrtodactylus cattienensis", help="Từ khóa tìm kiếm")
    parser.add_argument("--gene-file", type=str, default="gen_bank", help="File chứa danh sách gene để lọc")
    parser.add_argument("--output", type=str, default="results.csv", help="File CSV đầu ra")
    parser.add_argument("--limit", type=int, default=None, help="Giới hạn số lượng bản ghi XỬ LÝ (không phải số lượng tìm thấy)")
    parser.add_argument("--email", type=str, default="ngohanhhus@gmail.com", help="Email người dùng (yêu cầu bởi NCBI)")
    return parser.parse_args()

def process_and_save_records(webenv, query_key, count, gene_pattern, output_file, limit):
    """Xử lý các bản ghi (lọc, stream) và lưu vào file CSV."""
    batch_size = 100
    match_count = 0
    processed_count = 0
    
    fieldnames = ['accession', 'title', 'length', 'update_date', 'authors', 'journal']
    
    try:
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            # Sử dụng generator để stream records
            record_stream = stream_records(webenv, query_key, count, batch_size)
            
            for record in record_stream:
                if limit is not None and processed_count >= limit:
                    print(f"\nĐã đạt giới hạn xử lý {limit} bản ghi. Dừng lại.")
                    break
                
                processed_count += 1
                details = extract_record_details(record)
                title = details['title']
                
                # Apply filter if pattern exists
                if gene_pattern:
                    if not gene_pattern.search(title):
                        continue
                
                match_count += 1
                
                # Write to CSV immediately
                writer.writerow({
                    'accession': details['accession'],
                    'title': details['title'],
                    'length': details['length'],
                    'update_date': details['update_date'],
                    'authors': details['authors'],
                    'journal': details['journal']
                })
                
                # Print progress (optional: print every N matches or simply just print)
                print(f"{match_count}. Accession: {details['accession']}")
                print(f"   Title   : {title}")
                print(f"   Length  : {details['length']} bp")
                print(f"   Update  : {details['update_date']}")
                print(f"   Authors : {details['authors']}")
                print(f"   Journal : {details['journal']}")
                print("-" * 30)
                
    except KeyboardInterrupt:
        print("\nĐã dừng bởi người dùng (KeyboardInterrupt).")
    except Exception as e:
        print(f"\nLỗi: {e}")
            
    print(f"\nHoàn thành. Đã xử lý {processed_count} bản ghi.")
    print(f"Tổng số bản ghi thỏa mãn điều kiện lọc: {match_count}")
    print(f"Kết quả đã được lưu (stream) vào file '{output_file}'.")

def main():
    args = parse_arguments()
    
    # Set email for Entrez
    Entrez.email = args.email
    
    search_term = args.term
    gene_file = args.gene_file
    output_file = args.output
    limit = args.limit
    
    gene_pattern = load_gene_patterns(gene_file)
    count, webenv, query_key = search_nuccore(search_term)
    
    if count == 0:
        return
        
    process_and_save_records(webenv, query_key, count, gene_pattern, output_file, limit)

if __name__ == "__main__":
    main()
