"""Prepare bilingual narration and scene specifications from the original capture list."""
import json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
original=json.loads((P/'storyboard/original_ja.json').read_text())
scenes={'ja':[],'en':[]}
def add(kind,ja,en,**extra):
    for lang,values in [('ja',ja),('en',en)]:
        title,sub,voice,*body=values
        scene=dict(kind=kind,title=title,sub=sub,voice=voice,**extra)
        if body:scene['body']=body[0]
        scenes[lang].append(scene)
add('hero',
('過去を修復し、新しい現在へ','Ultraverse｜DB修復と遡及的 What-if 分析','過去の誤りを修正したら、現在のデータベースはどう変わるでしょうか。ウルトラバースは、過去に戻り、取引を修復し、その影響を現在まで再計算します。この動画では、その原理と高速化の仕組みを説明し、コメの価格登録とクーポン二重利用の修復を実演します。'),
('Repair the past. Recompute the present.','Ultraverse | Database repair and retroactive what-if analysis','What would the database look like today if a past mistake had been corrected? Ultraverse goes back to the past, repairs a transaction, and recomputes its consequences up to the present. We first explain the principle and the technology, then demonstrate repairs to a rice price registration and a duplicate coupon redemption.'))
add('cards',
('コミットは、通常のROLLBACKの境界','誤った業務処理でも、コミット済みなら通常の取消しはできない','従来のトランザクションでは、コミットする前ならロールバックできます。しかし、コミットした処理を後から通常のロールバックで取り消すことはできません。だからといって、データベースを一切修復できないわけではありません。実際には、新しい訂正処理や補償トランザクションを追加し、関連データを直す必要があります。',[
['COMMIT前','ROLLBACK','未確定の更新を取り消す'],['COMMIT後','訂正・補償','新しい取引で業務状態を修復'],['難しさ','後続への影響','依存する処理も整合させる']]),
('Commit is the boundary of ordinary rollback','A committed business mistake requires a separate repair mechanism','In conventional transaction processing, rollback can undo changes before commit. Once a transaction has committed, an ordinary rollback cannot cancel it retroactively. This does not mean that a database can never be repaired. Applications instead issue new corrective or compensating transactions. The difficult part is keeping later, dependent business results consistent.',[
['BEFORE COMMIT','ROLLBACK','Undo uncommitted changes'],['AFTER COMMIT','Repair / compensate','Issue new corrective transactions'],['THE CHALLENGE','Later effects','Keep dependent results consistent']]))
add('booking',
('例：飛行機のダブルブッキング','予約行だけを直しても、請求や座席割当は元に戻らない','例えば、業務上の不具合で、同じ座席に二つの予約が確定してしまったとします。その後には、請求、座席割当、通知などの処理が続きます。予約行を一つ削除するだけでは、これらの結果まで自動的には整いません。通常は、返金や予約変更など、業務ごとの補償が必要になります。', ['同一座席に2件の予約','予約A・予約Bが確定','請求・座席割当・通知','予約行の削除だけでは不十分','返金・振替などの補償が必要']),
('Example: a double-booked flight seat','Changing one reservation does not repair every downstream result','Suppose an application defect causes two reservations for the same seat to commit. Billing, seat allocation, and notifications follow. Deleting one reservation row does not automatically repair those downstream consequences. Conventional applications need business-specific compensation, such as refunds and rebooking.', ['Two reservations, one seat','Reservation A and B committed','Billing, allocation, notifications','Deleting one row is insufficient','Refunds and rebooking may be needed']))
for phase in [1,2,3]:
    js=[
('① 過去へ戻る','Go back in the past｜修正対象より前のDB状態へ','ウルトラバースでは、まず過去の状態へ戻ります。図の上段は、誤った取引から現在まで続いた元の履歴です。下段に、修正対象より前の状態から、別の履歴を作ります。ここでいう時間旅行は、データベースと記録された業務処理の履歴に対する操作です。'),
('② 過去の取引を修復する','DB repair｜取引の修正・追加・削除','次に、過去の取引を修正、追加、あるいは削除します。例えば、誤った価格登録を直す、抜けていた訂正処理を追加する、または不正なクーポン利用を削除します。この修復点から、新しいデータベースの履歴が分岐します。'),
('③ 新しい現在へ戻る','Go back to the future｜新しいDB universeを生成','そして、修復の影響を受ける後続処理を、業務ロジックに従って再計算します。過去を変えた結果として、現在の支払額や会員ランクも変わります。こうして得られるのが、新しいデータベース・ユニバースです。元の現在と比較し、修復結果や、もしもの影響を検証できます。')][phase-1]
    es=[
('1. Go back in the past','Return to a database state before the target transaction','First, go back to a past state. The upper timeline shows the original history, from an erroneous transaction to the present. Below it, we construct an alternative history starting before that transaction. Time travel here operates on the database and its recorded business transaction history.'),
('2. Repair the past transaction','Modify, insert, or delete a historical transaction','Next, modify, insert, or delete a transaction in the past. Correct an erroneous price registration, insert a missing corrective operation, or remove a fraudulent coupon redemption. This repair point creates a branch in the database history.'),
('3. Go back to the future','Generate a new database universe at the present time','Then recompute the affected later operations according to the business logic. Changing the past can change present-day payments and membership tiers. The result is a new database universe. Comparing it with the original present lets us inspect a repair or explore a what-if scenario.')][phase-1]
    add('timeline',js,es,phase=phase)
add('flow',
('技術① トランザクション内の依存関係','動的シンボリック実行で、データと制御の依存関係を捉える','高速化の第一の鍵は、一つのトランザクションの内部です。ウルトラバースは、動的シンボリック実行を用いて、データベースから読み取った値が、計算や条件分岐を経て、どの更新に影響するかを捉えます。この業務処理を、データベースの状態に関する意味を保つ、コンパクトなSQLプロシージャとして表現します。',[
'月間支出をSELECT','金額からポイントを計算','金額 ≥ 20,000円？','Silverへ更新','Bronzeを維持','アプリ処理 → SQLプロシージャ']),
('Technology 1: dependencies inside a transaction','Dynamic symbolic execution captures data and control dependencies','The first key is inside a single transaction. Ultraverse uses dynamic symbolic execution to capture how values read from the database influence calculations, branches, and updates. It represents this business logic as a compact SQL procedure that preserves its effect on persistent database state.',[
'SELECT monthly spending','Compute loyalty points','Amount ≥ 20,000 yen?','Update to Silver','Keep Bronze','Application logic → SQL procedure']))
add('cards',
('値だけでなく、分岐も再評価する','過去のSQL文をそのまま流すだけでは、業務の意味を保てない','例えば、月間支出が2万円以上なら、シルバー会員にするという条件です。過去の価格を直して支出が2万円を超えたら、会員ランクの判定も変わらなければなりません。実際に記録された更新SQLを、そのまま再実行するだけでは、この分岐の変化を捉えられません。トランザクション内部の計算と制御の依存関係を保つことが、正しい再計算につながります。',[
['元の入力','19,495円','2万円未満 → Bronze'],['修正した入力','20,037円','2万円以上 → Silver'],['再実行','分岐も再評価','新たに150円クーポンを発行']]),
('Re-evaluate branches, not just values','Replaying a fixed list of recorded SQL statements can miss changed decisions','For example, a household becomes a Silver member when monthly spending reaches twenty thousand yen. If a price correction pushes spending over that threshold, the membership decision must change too. Replaying only the originally recorded update statements can miss this change in control flow. Preserving the calculations and branches inside the transaction is essential for correct recomputation.',[
['ORIGINAL INPUT','19,495 yen','Below threshold → Bronze'],['CORRECTED INPUT','20,037 yen','Above threshold → Silver'],['REPLAY','Re-evaluate branch','Issue a new 150-yen coupon']]))
add('dependency',
('技術② トランザクション間の依存関係','DBの参照・更新から、影響が伝わる取引を追跡','第二の鍵は、トランザクション間の依存関係です。ある取引が更新したデータを、後の取引が参照するなら、変更の影響が伝わる可能性があります。ウルトラバースは、クエリが参照、更新し得る列や行を分析して、この関係を追跡します。変更の影響を受けない処理を除外し、依存関係が衝突しない処理は並列に再実行します。',[
'価格修正','購入額','ポイント','会員ランク','クーポン','無関係な世帯の取引','影響する取引のみ再実行｜独立した処理を並列化']),
('Technology 2: dependencies between transactions','Database reads and writes connect one transaction to the next','The second key is dependency tracking between transactions. If one transaction writes data that a later transaction reads, the change can propagate. Ultraverse analyzes the columns and rows that queries may read or write to track these dependencies. It excludes unaffected work and replays mutually independent operations in parallel.',[
'Price repair','Purchase total','Points','Member tier','Coupon','Unrelated household transactions','Selective replay of affected work | Parallel replay when independent']))
add('cards',
('二層の分析が、スケーラビリティの鍵','動的シンボリック実行 ＋ DBのクエリ依存関係分析','動的シンボリック実行だけでは、長い取引履歴のうち、どこまで再実行すべきかを効率よく限定できるとは限りません。ウルトラバースは、トランザクション内の意味を捉える仕組みと、データベースを介した取引間の依存関係分析を組み合わせます。前者が業務ロジックを保ち、後者が再実行量を減らします。この二層の組み合わせが、高いスケーラビリティのポイントです。',[
['トランザクション内','動的シンボリック実行','計算・分岐をSQLで表現'],['トランザクション間','参照・更新の依存関係','無関係な処理を除外'],['組み合わせ','高速な再計算','選択的実行 ＋ 安全な並列化']]),
('Two levels of analysis enable scalability','Dynamic symbolic execution + database query dependency analysis','Dynamic symbolic execution alone does not automatically make replay over a long transaction history scalable. Ultraverse combines application semantics within a transaction with database dependency analysis across transactions. The first preserves business logic; the second reduces the amount of work to replay. Selective replay and safe parallelism are what turn this combination into a scalable approach.',[
['WITHIN A TRANSACTION','Symbolic execution','Represent calculations and branches'],['BETWEEN TRANSACTIONS','Read / write dependencies','Exclude unaffected operations'],['COMBINED','Efficient recomputation','Selective replay + safe parallelism']]))
add('cards',
('実演：小売業務の過去を修復する','米価格の修正と、不正なクーポン二重利用の削除','ここからは小売業務の実演です。データは実際の購買履歴に、公的なコメの価格と、モデルで生成したコメの購入を組み合わせています。対象は2,467世帯、チェックポイント後の取引は225,613件です。購買履歴を固定し、会計、ポイント、会員ランクなどの業務上の結果を再計算します。需要予測ではありません。',[
['実購買データ','2,467世帯','dunnhumby Complete Journey'],['米価格','日本84都市','e-Stat ＋ 米購入モデル'],['再計算する履歴','225,613件','チェックポイント後の取引']]),
('Demo: repairing retail transaction history','Correct a rice price and remove a duplicate coupon redemption','We now demonstrate retail database repair. The dataset combines real shopping histories with official Japanese rice prices and modeled rice purchases. It covers 2,467 households and 225,613 transactions after the checkpoint. Holding purchase history fixed, we recompute accounting, points, and membership outcomes. This is not a demand forecasting experiment.',[
['REAL SHOPPING HISTORY','2,467 households','dunnhumby Complete Journey'],['RICE PRICES','84 Japanese cities','e-Stat + modeled rice purchases'],['TRANSACTION HISTORY','225,613','Transactions after the checkpoint']]))
# Preserve recorded screen sequences and measured results. Translate the surrounding explanation.
translations={
6:('Demo 1: correct a historical rice price','Tokyo, October 2024 | 3,285 → 3,787 yen','Here is the recorded application. We correct a rice price registered for a Tokyo store in October. Select Ultraverse replay, then load the checkpoint.'),
7:('Select the transactions that need replay','Identify affected work in a history of about 226,000 transactions','After loading, the application shows the transactions selected for replay. We then start replay to recompute the effects of the correction. Checkpoint loading took 77.73 seconds and is measured separately from replay.'),
8:('Replay the price correction','10.352 seconds | 4,823 transactions replayed','This replay completed in 10.352 seconds. It executed 4,823 transactions, or 2.14 percent of the history. The correction changed 76 rows across six tables.'),
9:('A correction reaches the following month','Spending → membership tier → coupon → next purchase','For one household, monthly spending crosses twenty thousand yen. Its tier changes from Bronze to Silver, generating a new 150-yen coupon. The payment for a purchase in the following month changes too. This illustrates the business consequences of a corrected historical input.'),
10:('Demo 2: remove a duplicate coupon redemption','Scenario 3 | Compare Ultraverse with full replay','Next, remove a fraudulent duplicate redemption from the past. We compare Ultraverse and full replay using the same checkpoint and the same correction.'),
11:('Ultraverse replays just 68 transactions','Replay: 0.174 s | Replay start to displayed results: 1.26 s','Ultraverse replayed just 68 transactions out of roughly 226,000. Replay took 0.174 seconds. The displayed time from replay start to results was 1.26 seconds. These figures exclude checkpoint loading.'),
12:('Repair payments and manufacturer settlement','Duplicate discount: 200 → 100 yen | Payment: 8,679 → 8,787 yen','The duplicate discount is corrected from two hundred to one hundred yen. The payment, monthly spending, and manufacturer settlement are updated. Four rows in four tables change. There is no changed points row in this particular case.'),
13:('Full replay executes 225,612 transactions','Includes transactions unaffected by the correction','Full replay processes all 225,612 transactions remaining after the deletion, including unrelated work. It takes several minutes. This video speeds through the captured progress screens and omits waiting time; the elapsed times shown by the application are the recorded measurements.'),
14:('Full replay produces the same four displayed changes','Replay: 459.107 s | Replay start to displayed results: 483.78 s','Full replay finished in 459.107 seconds, or 483.78 seconds through result generation. The four changed rows shown in the interface match the Ultraverse result. This is a comparison of displayed changes, not an independent verification of the entire database.'),
}
for i in range(6,15):
    j=original[i].copy()
    if i==9:
        j['kind']='cards';j.pop('image',None)
        j['body']=[['月間支出','19,495 → 20,037円','世帯1870'],['会員ランク','Bronze → Silver','150円クーポンを発行'],['翌月の支払額','5,022 → 4,860円','税額も連動して変化']]
    for lang in ['ja','en']:
        s=j.copy()
        if lang=='en':
            s['title'],s['sub'],s['voice']=translations[i]
            s['note']='Recorded Japanese UI | English explanation | Waiting time edited'
            if i==9:s['body']=[['MONTHLY SPENDING','19,495 → 20,037 yen','Household 1870'],['MEMBERSHIP TIER','Bronze → Silver','New 150-yen coupon'],['NEXT PAYMENT','5,022 → 4,860 yen','Tax changes as well']]
        scenes[lang].append(s)
add('results',
('速度比較：何を含めるかで倍率が変わる','シナリオ3｜2026年12月9日の記録・各方式1回','今回の測定では、リプレイ開始から結果生成までで約384倍、リプレイ単体では約2,639倍でした。ただし、チェックポイント読み込みを含めると約9.1倍です。これらは今回の局所的な修復に対する測定であり、すべての処理で同じ倍率になるわけではありません。事前解析と初期データベース構築の時間は含めていません。'),
('Performance depends on the timing boundary','Scenario 3 | Recorded December 9, 2026 | One run per mode','In this recorded case, the speedup was about 384 times from replay start through result generation, and about 2,639 times for replay alone. Including checkpoint loading reduces the speedup to about 9.1 times. These are measurements for this localized repair, not a universal performance guarantee. Pre-analysis and initial database construction are excluded.'))
add('end',
('過去へ戻る → 修復 → 新しい現在へ','正しい業務ロジックと、少ない再実行を両立する','ウルトラバースは、過去へ戻り、修復し、新しい現在のデータベースを作ります。トランザクション内は動的シンボリック実行、トランザクション間はデータの参照と更新の依存関係で追跡します。二つを組み合わせることで、業務ロジックを保ちながら、必要な処理だけを高速に再計算できます。なお、送信済みの通知や実際の決済など、外部世界の出来事を巻き戻すものではありません。',[
'1つの取引内：計算と分岐を保持','取引間：影響する処理を選択・並列化','外部への通知・決済には別途補償が必要']),
('Go back. Repair. Return to a new present.','Preserve business logic while replaying less work','Ultraverse goes back to the past, repairs it, and constructs a new present-day database. Dynamic symbolic execution captures dependencies within a transaction. Database reads and writes capture dependencies between transactions. Together, they preserve business logic while making recomputation selective and fast. This does not reverse real-world events such as sent notifications or completed payments; those require separate compensation.',[
'Within a transaction: preserve calculations and branches','Between transactions: selective and parallel replay','External notifications and payments need separate compensation']))
from shorten_storyboard import shorten
scenes={lang:shorten(ss,lang) for lang,ss in scenes.items()}
from english_recording import update
scenes["en"]=update(scenes["en"])
for lang,ss in scenes.items():
    for i,s in enumerate(ss):
        s['id']=f'{i+1:02}'
        if lang=='ja':
            s['tts']=s['voice'].replace('米国','アメリカ').replace('米','コメ').replace('DB','データベース').replace('SQL','エスキューエル').replace('ROLLBACK','ロールバック').replace('Bronze','ブロンズ').replace('Silver','シルバー')
        else:s['tts']=s['voice']
    (P/f'storyboard/{lang}.json').write_text(json.dumps(ss,ensure_ascii=False,indent=2))
    (P/f'storyboard/narration_{lang}.md').write_text('\n\n'.join(f"## {s['id']}. {s['title']}\n\n{s['voice']}" for s in ss)+'\n')
print({k:len(v) for k,v in scenes.items()})
