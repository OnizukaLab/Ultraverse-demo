"""Shared concise edit: retain principles, remove repeated technology explanations in demos."""
import copy
# Indices refer to the full bilingual storyboard before this edit.
EDITS = [
(0, 'Ultraverse repairs historical mistakes and reconstructs the database that should exist today. Let us see the principle, the technology, and two retail examples.',
 'ウルトラバースは、過去の誤りを修復し、本来あるべき現在のデータベースを生成します。原理と、小売業務の二つの実演を紹介します。'),
(2, 'Ordinary rollback cannot undo a committed transaction. Consider a double-booked flight seat: deleting one reservation does not fix later bookings or payments. We must identify the downstream effects and the refunds or rebooking required.',
 'コミット済みの取引は、通常のロールバックでは取り消せません。飛行機のダブルブッキングでは、予約の削除だけでなく、後続の予約や支払いへの影響を特定し、補償する必要があります。'),
(5, 'Ultraverse first goes back to a state before the error. It then modifies, inserts, or deletes a historical transaction, and replays affected operations up to the present. This creates a new database universe. Comparing the two present states reveals what must change.',
 '誤りより前に戻り、過去の取引を修正、追加、または削除します。影響する処理を現在まで再実行すると、新しいデータベースの世界が生まれます。元の現在と比べ、訂正すべき結果を特定します。'),
(6, 'Inside each transaction, dynamic symbolic execution tracks how database values influence calculations, branches, and updates. It preserves this logic in a compact SQL procedure. When corrected spending crosses a membership threshold, replay can take a different branch and update the tier.',
 '取引内部では、動的シンボリック実行で、計算、条件分岐、更新の依存関係を追跡し、業務ロジックを保持します。修正後の支出が基準額を超えれば、分岐を再評価し、会員ランクも変更できます。'),
(8, 'Between transactions, database read and write dependencies identify where changes can propagate. Ultraverse skips unaffected work and runs independent operations in parallel. Combining these two levels preserves application logic while scaling beyond what dynamic symbolic execution alone achieves.',
 '取引間では、データの参照と更新から変更の伝搬先を特定し、無関係な処理を省略、独立した処理を並列化します。この二層の組合せで、動的シンボリック実行だけでは得られない高いスケーラビリティを実現します。'),
(11, 'Our recorded retail demo covers 2,467 households and about 226,000 transactions after the checkpoint. First, correct the Tokyo rice price from 3,285 to 3,787 yen. Select Ultraverse replay and load the checkpoint. Purchase history stays fixed throughout this analysis.',
 '実演は2,467世帯、約22万6千件の取引です。コメの登録価格を3,285円から3,787円に訂正し、チェックポイントを読み込みます。購買履歴は固定しています。'),
(13, 'Start replay. The recorded run processed 4,823 transactions in 10.352 seconds, changing 76 rows across six tables. Loading time is excluded. Waiting has been shortened in this video.',
 'リプレイを開始します。記録された実行では、4,823件を10.352秒で処理し、六つのテーブルで76行が変化しました。読込時間は含みません。動画では待ち時間を短縮しています。'),
(14, 'For household 1870, spending rises above twenty thousand yen. Bronze becomes Silver, a new 150-yen coupon appears, and the next month\'s payment falls from 5,022 to 4,860 yen. These are the downstream outcomes that require correction.',
 '世帯1870では、支出が2万円を超え、ブロンズからシルバーになります。150円のクーポンが新たに発行され、翌月の支払額も5,022円から4,860円へ変わります。後続の結果まで訂正対象になります。'),
(15, 'Next, delete a duplicate coupon redemption. We compare selective and full replay using the same checkpoint and correction.',
 '次に、過去のクーポン二重利用を削除します。同じチェックポイントと訂正内容で、ウルトラバースと全件再実行を比較します。'),
(16, 'Ultraverse replays only 68 transactions. Replay takes 0.174 seconds, or 1.26 seconds through result generation, excluding checkpoint loading.',
 'ウルトラバースは68件だけを再実行します。リプレイは0.174秒、結果生成までで1.26秒です。チェックポイント読込は含みません。'),
(17, 'The discount changes from two hundred to one hundred yen. Payment becomes 8,787 yen, and spending and manufacturer settlement change too: four affected rows in total.',
 '割引は200円から100円に訂正され、支払額は8,787円になります。月間支出とメーカー精算も変わり、合計四行が訂正されます。'),
(20, 'Full replay produces the same four displayed changes. Through result generation, this single recorded comparison shows a 384-fold speedup. Including checkpoint loading, it is 9.1-fold. Pre-analysis and initial database creation are excluded; whole-database equality was not independently verified.',
 '全件再実行でも、画面上の四行の変更は一致しました。今回一回ずつの測定では、結果生成までで384倍、チェックポイント読込込みで9.1倍です。事前解析と初期構築は含まず、データベース全体の一致を独立検証したものではありません。'),
(21, 'The benefit is identifying compensation targets from transaction history, within the recorded and replayable scope. Actual refunds, rebooking, and notifications still need separate execution. Ultraverse shows which database outcomes must be repaired.',
 '記録され再実行できる範囲で、取引履歴から補償対象を特定できます。実際の払い戻しや通知は別途必要ですが、何を修復すべきかが分かります。')
]
def shorten(full,lang):
    result=[]
    for old,en,ja in EDITS:
        s=copy.deepcopy(full[old]);s['voice']=ja if lang=='ja' else en
        if old==5:
            s['title']='過去へ戻る → 修復 → 新しい現在へ' if lang=='ja' else 'Go back → repair → return to a new present'
        if old==13:
            s['images']=['run1_0.png','run1_1.png','run1_4.png','result1_0.png']
        if old==21:
            s['sub']='取引履歴から補償対象を特定する' if lang=='ja' else 'Identify compensation targets from transaction history'
            s['body']=['修復前後のDBを比較し、補償対象を特定','網羅性は、記録・再実行可能な範囲に依存','実際の払い戻し・通知は別途実行'] if lang=='ja' else ['Compare database states to identify compensation targets','Completeness depends on recorded, replayable operations','Execute real-world refunds and notifications separately']
        s['scene_count']=len(EDITS);result.append(s)
    return result
