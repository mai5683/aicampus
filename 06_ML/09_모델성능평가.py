"""
모델의 성능평가 (Classification Metrics)

정확도(Accuracy)만으로는 모델의 성능을 온전하게 평가하기 어렵습니다

만약, 불량률이 1%인 공정이 있다고 가정해 보겠습니다
정확도만 높일 생각이라면 편하게 다 정상이라고 판정하면 됩니다
(손가락 까딱 안하고 99% 달성)
이런 상황을 방지하기 위해 다음과 같은 지표들을 추가로 검토합니다.

혼동 행렬(Confusion Matrix) = 실제 정답과 모델의 예측결과를 비교한 표

지금의 목표를 불량품을 찾는 것이라고 가정하면...
- T(True)는 예측이 맞은 것을 의미
    - TP (True Positive) - 예측 : 불량 (P) → 정답!  (불량이라는 예측이 맞았다)
    - TN (True Negative) - 예측 : 불량 (N) → 정답!  (불량이 아니라는 예측이 맞았다)
- F(False)는 예측이 틀린 것을 의미
    - FP (False Positive) - 예측 : 불량 (P) → 오답! (불량이라는 예측이 틀렸다)
            → 정상을 불량으로 판정했다 (불량 → 정상, 1종 오류 α)
    - FN (False Negative) - 예측 : 불량 (N) → 오답! (불량이 아니라는 예측이 틀렸다)
            → 불량을 정상으로 판정했다 (정상 → 불량, 2종 오류 β)
"""
from sklearn.metrics import confusion_matrix, accuracy_score, precision_score, recall_score, f1_score, \
    classification_report

# 실제 정답 준비 (0=정상, 1=불량)
y_test =        [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]

# 예측 결과 샘플 준비
predictions =   [0, 0, 1, 1, 0, 1, 0, 1, 1, 1]

# 1. 혼동행렬 정보 확인
# - 혼동행렬 정보 추출 (실제, 예측)
# - [ [TN, FP] , [FN, TP] ]
cm = confusion_matrix(y_test, predictions)
print(cm)
print(type(cm))

print(cm.flatten())
print(cm.ravel())

TN, FP, FN, TP = cm.ravel()
print(f"불량이라고 예측했는데 맞은 경우(TP) = {TP}")
print(f"정상이라고 예측했는데 맞은 경우(TN) = {TN}")
print(f"불량이라고 예측했는데 틀린 경우(FP) = {FP}")
print(f"정상이라고 예측했는데 틀린 경우(FN) = {FN}")

# 2. 주요 평가 지표 (중요 : 양성(positive) == 불량)
# (1) 정확도(Accuracy) : 얼마나 맞췄어요? (몇 개중 몇개 맞췄니?)
# = (T로 시작하는거) / 전체 = (TP + TN) / (TP + TN + FP + FN)
print(f"정확도 = {accuracy_score(y_test, predictions)}")
print(f"정확도 = {(TP + TN) / (TP + TN + FP + FN)}")

# (2) 정밀도(Precision) : 불량이라고 예측한 것 중 진짜 불량은 얼마나 돼요?
# = TP / P로 끝나는거 = TP / (TP + FP)
# - 이 수치가 낮아진다는건 불량을 더 많이 놓친다는 뜻
# - 이 수치를 높여야 하는 상황은 불량을 놓쳤을 때의 비용소모가 큰 경우 (ex : 스팸메일)
print(f"정밀도 = {precision_score(y_test, predictions)}")
print(f"정밀도 = {TP / (TP + FP)}")

# (3) 재현율(Recall) : 진짜 불량 중에 모델이 불량으로 판정한 비율
# - 진짜 불량이라는 것은 불량이라고 했는데 맞은것(TP)과 불량이 아니라고 했는데 틀린것(FN)의 합계
# = TP / (TP + FN)
# - 암처럼 잡아야 하는걸 놓쳤을 때의 손해가 막심한 경우 중요한 지표
# - 검사기준을 완화해서라도 이 수치를 높이기 위해서 노력을 해야함 (반대로 정밀도는 낮아짐)
print(f"재현율 = {recall_score(y_test, predictions)}")
print(f"재현율 = {TP / (TP + FN)}")

# (4) F1 점수 (F1-Score) : 정밀도와 재현율의 조화 평균
# F1-Score = 2 * (정밀도 x 재현율) / (정밀도 + 재현율)
recall = recall_score(y_test, predictions)
precision = precision_score(y_test, predictions)
print(f"F1-Score = {f1_score(y_test, predictions)}")
print(f"F1-Score = {2 * (recall * precision) / (recall + precision)}")

# 3. 종합 평가 결과
print(classification_report(
    y_test,
    predictions,
    target_names = ["Normal", "Defect"]
))

