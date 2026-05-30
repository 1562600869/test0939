#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import datetime

DATA_FILE = os.path.expanduser("~/.soap_batch.json")
VALID_OIL_TYPES = {"橄榄油", "椰子油", "棕榈油", "甜杏仁油", "混合"}


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"batches": [], "next_id": 1}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def cmd_add_batch(args):
    if args.oil_type not in VALID_OIL_TYPES:
        print(f"错误: 基础油类型必须是以下之一: {', '.join(VALID_OIL_TYPES)}", file=sys.stderr)
        sys.exit(1)

    data = load_data()
    batch = {
        "id": data["next_id"],
        "name": args.name,
        "oil_type": args.oil_type,
        "oil_weight": args.oil_weight,
        "additive": args.additive,
        "date": args.date,
        "count": args.count,
        "cost": args.cost,
        "ready_date": None,
        "sold": 0,
        "sales": []
    }
    data["batches"].append(batch)
    data["next_id"] += 1
    save_data(data)
    print(f"已添加批次: {batch['name']} (ID: {batch['id']})")


def cmd_cure(args):
    data = load_data()
    batch = next((b for b in data["batches"] if b["id"] == args.id), None)
    if not batch:
        print(f"错误: 找不到 ID 为 {args.id} 的批次", file=sys.stderr)
        sys.exit(1)

    batch["ready_date"] = args.ready_date
    save_data(data)
    print(f"批次 {batch['name']} (ID: {args.id}) 已标记熟成完成，日期: {args.ready_date}")


def cmd_sell(args):
    data = load_data()
    batch = next((b for b in data["batches"] if b["id"] == args.id), None)
    if not batch:
        print(f"错误: 找不到 ID 为 {args.id} 的批次", file=sys.stderr)
        sys.exit(1)

    remaining = batch["count"] - batch["sold"]
    if args.count > remaining:
        print(f"错误: 库存不足，剩余 {remaining} 块", file=sys.stderr)
        sys.exit(1)

    sale = {
        "count": args.count,
        "price_each": args.price_each,
        "date": datetime.now().strftime("%Y-%m-%d")
    }
    batch["sales"].append(sale)
    batch["sold"] += args.count
    save_data(data)
    total = args.count * args.price_each
    print(f"已出售 {args.count} 块，总计 {total} 分 ({total / 100:.2f} 元)")


def cmd_profit(args):
    data = load_data()
    batch = next((b for b in data["batches"] if b["id"] == args.id), None)
    if not batch:
        print(f"错误: 找不到 ID 为 {args.id} 的批次", file=sys.stderr)
        sys.exit(1)

    if not batch["sales"]:
        print(f"暂无出售记录，当前成本 {batch['cost']} 分 ({batch['cost'] / 100:.2f} 元)")
        return

    total_sales = sum(s["count"] * s["price_each"] for s in batch["sales"])
    profit = total_sales - batch["cost"]
    print(f"批次: {batch['name']}")
    print(f"成本: {batch['cost']} 分 ({batch['cost'] / 100:.2f} 元)")
    print(f"出售总额: {total_sales} 分 ({total_sales / 100:.2f} 元)")
    print(f"利润: {profit} 分 ({profit / 100:.2f} 元)")


def cmd_inventory(args):
    data = load_data()
    if not data["batches"]:
        print("暂无批次记录")
        return

    print(f"{'ID':<5} {'名称':<20} {'总数':<6} {'已售':<6} {'剩余':<6} {'状态':<10}")
    print("-" * 60)
    for batch in data["batches"]:
        remaining = batch["count"] - batch["sold"]
        status = "已熟成" if batch["ready_date"] else "未熟成"
        print(f"{batch['id']:<5} {batch['name']:<20} {batch['count']:<6} {batch['sold']:<6} {remaining:<6} {status:<10}")


def main():
    parser = argparse.ArgumentParser(description="手工香皂生产批次管理工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    parser_add = subparsers.add_parser("add-batch", help="添加新批次")
    parser_add.add_argument("name", help="批次名称")
    parser_add.add_argument("--oil-type", required=True, choices=sorted(VALID_OIL_TYPES), help="基础油类型")
    parser_add.add_argument("--oil-weight", type=int, required=True, help="油脂重量(克)")
    parser_add.add_argument("--additive", required=True, help="添加物")
    parser_add.add_argument("--date", required=True, help="生产日期")
    parser_add.add_argument("--count", type=int, required=True, help="生产数量")
    parser_add.add_argument("--cost", type=int, required=True, help="成本(分)")

    parser_cure = subparsers.add_parser("cure", help="标记熟成完成")
    parser_cure.add_argument("id", type=int, help="批次ID")
    parser_cure.add_argument("--ready-date", required=True, help="熟成完成日期")

    parser_sell = subparsers.add_parser("sell", help="记录销售")
    parser_sell.add_argument("id", type=int, help="批次ID")
    parser_sell.add_argument("--count", type=int, required=True, help="出售数量")
    parser_sell.add_argument("--price-each", type=int, required=True, help="单价(分)")

    parser_profit = subparsers.add_parser("profit", help="计算利润")
    parser_profit.add_argument("id", type=int, help="批次ID")

    subparsers.add_parser("inventory", help="查看库存")

    args = parser.parse_args()

    if args.command == "add-batch":
        cmd_add_batch(args)
    elif args.command == "cure":
        cmd_cure(args)
    elif args.command == "sell":
        cmd_sell(args)
    elif args.command == "profit":
        cmd_profit(args)
    elif args.command == "inventory":
        cmd_inventory(args)


if __name__ == "__main__":
    main()
