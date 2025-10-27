from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple

# データ格納用のリスト
books: List[Dict] = []
members: List[Dict] = []
borrow_records: List[Dict] = []

# 定数定義
MAX_BORROW_LIMIT = 5
FINE_PER_DAY = 100
DEFAULT_BORROW_DAYS = 7

class LibraryError(Exception):
    """図書館システム専用の例外クラス"""
    pass

def get_current_date() -> str:
    """現在の日付を文字列で返す"""
    return datetime.now().strftime("%Y-%m-%d")

def get_due_date(borrow_date: str, days: int = DEFAULT_BORROW_DAYS) -> str:
    """返却期限日を計算する"""
    borrow_datetime = datetime.strptime(borrow_date, "%Y-%m-%d")
    due_datetime = borrow_datetime + timedelta(days=days)
    return due_datetime.strftime("%Y-%m-%d")

def calculate_overdue_days(due_date: str, return_date: str = None) -> int:
    """延滞日数を計算する"""
    if return_date is None:
        return_date = get_current_date()
    
    due_datetime = datetime.strptime(due_date, "%Y-%m-%d")
    return_datetime = datetime.strptime(return_date, "%Y-%m-%d")
    
    overdue_days = (return_datetime - due_datetime).days
    return max(overdue_days, 0)

def find_book_by_id(book_id: str) -> Optional[Dict]:
    """図書IDで図書を検索する"""
    return next((book for book in books if book["book_id"] == book_id), None)

def find_member_by_id(member_id: str) -> Optional[Dict]:
    """会員IDで会員を検索する"""
    return next((member for member in members if member["member_id"] == member_id), None)

def get_member_active_borrows(member_id: str) -> List[Dict]:
    """会員の現在の借用記録を取得する"""
    return [record for record in borrow_records 
            if record["member_id"] == member_id and not record["returned"]]

def add_book(book_id: str, title: str, author: str, copies: int) -> None:
    """図書を追加する"""
    if find_book_by_id(book_id):
        raise LibraryError(f"図書ID「{book_id}」の本は既に存在します。")
    
    if copies <= 0:
        raise LibraryError("冊数は1以上である必要があります。")
    
    book = {
        "book_id": book_id,
        "title": title,
        "author": author,
        "copies": copies,
        "available_copies": copies
    }
    
    books.append(book)
    print(f"図書「{title}」（ID: {book_id}, 著者: {author}, 冊数: {copies}）を追加しました。")

def list_books() -> None:
    """図書一覧を表示する"""
    if not books:
        print("現在、登録されている図書はありません。")
        return
    
    print("--- 図書一覧 ---")
    print(f"{'ID':<10} {'タイトル':<20} {'著者':<15} {'総冊数':<6} {'在庫':<6}")
    print("-" * 70)
    
    for book in books:
        print(f"{book['book_id']:<10} {book['title']:<20} {book['author']:<15} "
              f"{book['copies']:<6} {book['available_copies']:<6}")

def search_book(book_id: str) -> None:
    """図書を検索する"""
    book = find_book_by_id(book_id)
    if not book:
        print(f"図書ID「{book_id}」の本は存在しません。")
        return
    
    print(f"ID: {book['book_id']}")
    print(f"タイトル: {book['title']}")
    print(f"著者: {book['author']}")
    print(f"総冊数: {book['copies']}")
    print(f"在庫: {book['available_copies']}")

def add_member(member_id: str, name: str) -> None:
    """会員を追加する"""
    if find_member_by_id(member_id):
        raise LibraryError(f"会員ID「{member_id}」の会員は既に存在します。")
    
    if not name.strip():
        raise LibraryError("会員名は空白にできません。")
    
    member = {
        "member_id": member_id,
        "name": name.strip(),
        "registration_date": get_current_date()
    }
    
    members.append(member)
    print(f"会員「{name}」（ID: {member_id}）を追加しました。")

def list_members() -> None:
    """会員一覧を表示する"""
    if not members:
        print("現在、登録されている会員はいません。")
        return
    
    print("--- 会員一覧 ---")
    print(f"{'ID':<10} {'名前':<20} {'登録日':<12}")
    print("-" * 45)
    
    for member in members:
        registration_date = member.get('registration_date', '不明')
        print(f"{member['member_id']:<10} {member['name']:<20} {registration_date:<12}")

def borrow_book(book_id: str, member_id: str) -> None:
    """図書を貸し出す"""
    # 図書の存在確認
    book = find_book_by_id(book_id)
    if not book:
        raise LibraryError(f"図書ID「{book_id}」の本は存在しません。")
    
    # 会員の存在確認
    member = find_member_by_id(member_id)
    if not member:
        raise LibraryError(f"会員ID「{member_id}」の会員は存在しません。")
    
    # 在庫確認
    if book["available_copies"] <= 0:
        raise LibraryError(f"図書「{book['title']}」は現在貸出可能な冊数がありません。")
    
    # 貸出制限確認
    active_borrows = get_member_active_borrows(member_id)
    if len(active_borrows) >= MAX_BORROW_LIMIT:
        raise LibraryError(f"貸出可能数は{MAX_BORROW_LIMIT}冊までです。")
    
    # 貸出記録を作成
    borrow_date = get_current_date()
    due_date = get_due_date(borrow_date)
    
    borrow_record = {
        "book_id": book_id,
        "member_id": member_id,
        "borrow_date": borrow_date,
        "due_date": due_date,
        "returned": False,
        "return_date": None
    }
    
    borrow_records.append(borrow_record)
    book["available_copies"] -= 1
    
    print(f"図書「{book['title']}」を会員「{member['name']}」に貸し出しました。")
    print(f"返却期限: {due_date}")

def list_borrowed_books() -> None:
    """貸出中の図書一覧を表示する"""
    active_borrows = [record for record in borrow_records if not record["returned"]]
    
    if not active_borrows:
        print("現在、貸出中の図書はありません。")
        return
    
    print("--- 貸出中の図書一覧 ---")
    print(f"{'図書ID':<10} {'タイトル':<20} {'会員ID':<10} {'会員名':<15} {'貸出日':<12} {'返却期限':<12}")
    print("-" * 85)
    
    for record in active_borrows:
        book = find_book_by_id(record["book_id"])
        member = find_member_by_id(record["member_id"])
        
        if book and member:
            print(f"{record['book_id']:<10} {book['title']:<20} {record['member_id']:<10} "
                  f"{member['name']:<15} {record['borrow_date']:<12} {record['due_date']:<12}")

def return_book(book_id: str, member_id: str) -> None:
    """図書を返却する"""
    # 借用記録を検索
    borrow_record = None
    for record in borrow_records:
        if (record["book_id"] == book_id and 
            record["member_id"] == member_id and 
            not record["returned"]):
            borrow_record = record
            break
    
    if not borrow_record:
        raise LibraryError(f"図書ID「{book_id}」を会員ID「{member_id}」の会員は借りていません。")
    
    # 図書情報を取得
    book = find_book_by_id(book_id)
    if not book:
        raise LibraryError(f"図書ID「{book_id}」の本は存在しません。")
    
    # 返却処理
    return_date = get_current_date()
    borrow_record["returned"] = True
    borrow_record["return_date"] = return_date
    book["available_copies"] += 1
    
    # 延滞料金計算
    overdue_days = calculate_overdue_days(borrow_record["due_date"], return_date)
    fine = overdue_days * FINE_PER_DAY
    
    print(f"図書「{book['title']}」が返却されました。")
    if overdue_days > 0:
        print(f"延滞日数: {overdue_days}日, 延滞料金: {fine}円")

def calculate_fines() -> None:
    """延滞料金を計算・表示する"""
    active_borrows = [record for record in borrow_records if not record["returned"]]
    
    if not active_borrows:
        print("現在、貸出中の図書はありません。")
        return
    
    print("--- 延滞料金一覧 ---")
    print(f"{'図書ID':<10} {'タイトル':<20} {'会員ID':<10} {'会員名':<15} {'延滞日数':<8} {'延滞料金':<10}")
    print("-" * 85)
    
    total_fine = 0
    overdue_count = 0
    
    for record in active_borrows:
        book = find_book_by_id(record["book_id"])
        member = find_member_by_id(record["member_id"])
        
        if book and member:
            overdue_days = calculate_overdue_days(record["due_date"])
            fine = overdue_days * FINE_PER_DAY
            
            if overdue_days > 0:
                print(f"{record['book_id']:<10} {book['title']:<20} {record['member_id']:<10} "
                      f"{member['name']:<15} {overdue_days:<8} {fine:<10}円")
                total_fine += fine
                overdue_count += 1
    
    if overdue_count == 0:
        print("現在、延滞している図書はありません。")
    else:
        print(f"\n延滞図書数: {overdue_count}冊")
        print(f"延滞料金合計: {total_fine}円")

def show_member_borrow_history(member_id: str) -> None:
    """指定した会員の借用履歴を表示する"""
    member = find_member_by_id(member_id)
    if not member:
        raise LibraryError(f"会員ID「{member_id}」の会員は存在しません。")
    
    member_records = [record for record in borrow_records if record["member_id"] == member_id]
    
    if not member_records:
        print("この会員の借用履歴はありません。")
        return
    
    print(f"--- 会員「{member['name']}」（ID: {member_id}）の借用履歴 ---")
    
    # 現在借用中と返却済みに分類
    current_borrows = []
    returned_books = []
    
    for record in member_records:
        book = find_book_by_id(record["book_id"])
        if book:
            if record["returned"]:
                returned_books.append((book, record))
            else:
                current_borrows.append((book, record))
    
    # 現在借用中の図書を表示
    if current_borrows:
        print("\n【現在借用中】")
        for book, record in current_borrows:
            overdue_days = calculate_overdue_days(record["due_date"])
            status = f" (延滞{overdue_days}日)" if overdue_days > 0 else ""
            print(f"  図書: {book['title']} (ID: {record['book_id']}){status}")
            print(f"  貸出日: {record['borrow_date']}, 返却期限: {record['due_date']}")
    
    # 返却済みの図書を表示
    if returned_books:
        print("\n【返却済み】")
        for book, record in returned_books:
            return_info = f", 返却日: {record['return_date']}" if record.get('return_date') else ""
            print(f"  図書: {book['title']} (ID: {record['book_id']})")
            print(f"  貸出日: {record['borrow_date']}, 返却期限: {record['due_date']}{return_info}")
    
    print(f"\n借用回数合計: {len(member_records)}回")
    print(f"現在借用中: {len(current_borrows)}冊")

def display_menu() -> None:
    """メニューを表示する"""
    print("\n" + "="*50)
    print("        図書館管理システム")
    print("="*50)
    print("1:  図書を追加")
    print("2:  図書一覧を表示")
    print("3:  図書を検索")
    print("4:  会員を追加")
    print("5:  会員一覧を表示")
    print("6:  図書を貸し出す")
    print("7:  貸出中の図書一覧を表示")
    print("8:  図書を返却")
    print("9:  延滞料金を計算")
    print("10: 会員の借用履歴を表示")
    print("11: 終了")
    print("="*50)

def get_user_input(prompt: str, input_type: type = str):
    """ユーザー入力を取得し、型変換する"""
    while True:
        try:
            user_input = input(prompt).strip()
            if input_type == str:
                if not user_input:
                    print("入力が空です。再度入力してください。")
                    continue
                return user_input
            elif input_type == int:
                return int(user_input)
            else:
                return input_type(user_input)
        except ValueError:
            print(f"正しい{input_type.__name__}形式で入力してください。")

def main() -> None:
    """メイン関数"""
    print("図書館管理システムを開始します。")
    
    while True:
        try:
            display_menu()
            choice = get_user_input("操作を選択してください（1-11）: ", int)
            
            if choice == 1:
                book_id = get_user_input("図書IDを入力してください: ")
                title = get_user_input("タイトルを入力してください: ")
                author = get_user_input("著者名を入力してください: ")
                copies = get_user_input("冊数を入力してください: ", int)
                add_book(book_id, title, author, copies)
                
            elif choice == 2:
                list_books()
                
            elif choice == 3:
                book_id = get_user_input("検索する図書IDを入力してください: ")
                search_book(book_id)
                
            elif choice == 4:
                member_id = get_user_input("会員IDを入力してください: ")
                name = get_user_input("名前を入力してください: ")
                add_member(member_id, name)
                
            elif choice == 5:
                list_members()
                
            elif choice == 6:
                book_id = get_user_input("貸し出す図書IDを入力してください: ")
                member_id = get_user_input("会員IDを入力してください: ")
                borrow_book(book_id, member_id)
                
            elif choice == 7:
                list_borrowed_books()
                
            elif choice == 8:
                book_id = get_user_input("返却する図書IDを入力してください: ")
                member_id = get_user_input("会員IDを入力してください: ")
                return_book(book_id, member_id)
                
            elif choice == 9:
                calculate_fines()
                
            elif choice == 10:
                member_id = get_user_input("履歴を表示する会員IDを入力してください: ")
                show_member_borrow_history(member_id)
                
            elif choice == 11:
                print("図書館管理システムを終了します。")
                break
                
            else:
                print("無効な選択です。1-11の数字を入力してください。")
                
        except LibraryError as e:
            print(f"エラー: {e}")
        except KeyboardInterrupt:
            print("\n\nシステムを強制終了します。")
            break
        except Exception as e:
            print(f"予期しないエラーが発生しました: {e}")

if __name__ == "__main__":
    main()

