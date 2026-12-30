# M{n} SESSION_START — <主題名稱>

<!-- registry（可選；寫就要同 register.jsonl 一致；close／partial 同輪改 state／verdict）
pid:     M{n}
title:   <主題名稱>
state:   <open>
verdict: <partial>
flags:   <tag; tag>
owner:   M{n}
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
prereq:  <O##, O## (v10); M##, M## (v11)>
source:  <調律者原句／上游 doc:line>
-->

> **狀態**：<🟡 partial（<一句>）>
> 源頭：`01_problem_record.md`｜判詞：`final_result.md`

## 一、一句話

```text
<問題本體>
```

## 二、第一步（唔准跳）

```text
R1 <第一個 script：做咩／判準／預期 PASS>
R2 <…>
```

## 三、硬界線

```text
✗ <禁區 1>；✗ <禁區 2>
✓ <必須做嘅檢查>
```

## 四、入站／出站

```text
入站：<register handoff 邊條、日期>
出站：<交付後回執邊個 pid>
```

## 五、開工記錄（<YYYY-MM-DD>，append-only）

```text
session <id>（thread <id>）｜scope 已登記（roots N／read_roots N）
<寫入前／後嘅閘實證>
```

## 六、Handoff 處理記錄（append-only）

| 時戳 | 來源 pid | 內容 | 處置 | 日期 |
|:--|:--|:--|:--|:--|
| <…> | <…> | <…> | <…> | <…> |
