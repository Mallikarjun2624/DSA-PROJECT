"""CampusFind Flask Web Application (DSA Mini-Project)."""

from __future__ import annotations

from datetime import date
from functools import wraps
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for

from config import Config
from database import Database
from dsa.benchmark import run_benchmarks
from dsa.engine import CampusFindEngine
from dsa.matcher import DISCLAIMER as MATCH_DISCLAIMER
from dsa.models import VALID_CATEGORIES, VALID_LOCATIONS, VALID_STATUSES
from seed_data import seed_database_if_empty


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    db = Database(app.config["DATABASE_PATH"])
    engine = CampusFindEngine(db=db)
    engine.load_from_db()
    if db.count_items() == 0:
        seed_database_if_empty(engine)

    app.engine = engine

    def reviewer_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("is_reviewer"):
                flash("Reviewer authentication required to process claims.", "warning")
                return redirect(url_for("claims"))
            return view(*args, **kwargs)

        return wrapped

    @app.context_processor
    def inject_globals():
        return {
            "categories": VALID_CATEGORIES,
            "locations": VALID_LOCATIONS,
            "statuses": VALID_STATUSES,
            "is_reviewer": bool(session.get("is_reviewer")),
        }

    # ---------------- Web Views ----------------

    @app.route("/")
    def index():
        stats = engine.dashboard_stats()
        recent_items = list(reversed(engine.get_all_items()))[:6]
        top_matches = engine.get_all_match_suggestions()[:4]
        return render_template(
            "index.html",
            stats=stats,
            recent_items=recent_items,
            top_matches=top_matches,
        )

    @app.route("/items")
    def items():
        query = request.args.get("q", "").strip()
        field = request.args.get("field", "name").strip()
        lookup_key = request.args.get("lookup", "").strip()
        lookup_mode = request.args.get("lookup_mode", "id").strip()
        sort_by = request.args.get("sort_by", "").strip()
        sort_order = request.args.get("order", "asc").strip()
        filter_type = request.args.get("type", "").strip().lower()

        search_metrics = None
        hash_metrics = None
        sort_comparison = None
        display_items = engine.get_all_items()

        if lookup_key:
            display_items, hash_metrics = engine.lookup_hash(lookup_key, mode=lookup_mode)
        elif query:
            display_items, search_metrics = engine.search_linear(query, field=field)

        if filter_type in ("lost", "found"):
            display_items = [r for r in display_items if r.report_type == filter_type]

        if sort_by in ("name", "date"):
            result = engine.sort_items(
                sort_by=sort_by,
                algorithm="compare",
                descending=(sort_order == "desc"),
            )
            # Re-apply active search/filter subset while preserving metrics on full list
            valid_ids = {r.item_id for r in display_items}
            display_items = [r for r in result["items"] if r.item_id in valid_ids]
            sort_comparison = {
                "bubble": result["bubble"],
                "insertion": result["insertion"],
                "identical": result["identical"],
                "sort_by": sort_by,
                "order": sort_order,
            }

        return render_template(
            "items.html",
            items=display_items,
            query=query,
            field=field,
            lookup_key=lookup_key,
            lookup_mode=lookup_mode,
            sort_by=sort_by,
            sort_order=sort_order,
            filter_type=filter_type,
            search_metrics=search_metrics,
            hash_metrics=hash_metrics,
            sort_comparison=sort_comparison,
            total_active=len(engine.records_list),
        )

    @app.route("/report", methods=["GET", "POST"])
    def report():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            category = request.form.get("category", "").strip()
            description = request.form.get("description", "").strip()
            location = request.form.get("location", "").strip()
            item_date = request.form.get("date", date.today().isoformat()).strip()
            report_type = request.form.get("report_type", "lost").strip().lower()
            reporter_alias = request.form.get("reporter_alias", "Campus User").strip()

            if not name or not category or not location:
                flash("Item name, category, and location are required.", "error")
                return render_template("report.html", item=None, today=date.today().isoformat())

            record = engine.add_item(
                name=name,
                category=category,
                description=description,
                location=location,
                date=item_date,
                report_type=report_type,
                reporter_alias=reporter_alias,
            )
            flash(f"Added {record.report_type} item '{record.name}' ({record.item_id}) to Linked List.", "success")
            if record.report_type == "lost":
                return redirect(url_for("matches", item_id=record.item_id))
            return redirect(url_for("items"))

        return render_template("report.html", item=None, today=date.today().isoformat())

    @app.route("/items/<item_id>/edit", methods=["GET", "POST"])
    def edit_item(item_id: str):
        item = engine.get_item(item_id)
        if item is None:
            flash(f"Item '{item_id}' not found.", "error")
            return redirect(url_for("items"))

        if request.method == "POST":
            engine.update_item(
                item_id,
                name=request.form.get("name", item.name),
                category=request.form.get("category", item.category),
                description=request.form.get("description", item.description),
                location=request.form.get("location", item.location),
                date=request.form.get("date", item.date),
                report_type=request.form.get("report_type", item.report_type),
                status=request.form.get("status", item.status),
                reporter_alias=request.form.get("reporter_alias", item.reporter_alias),
            )
            flash(f"Updated record '{item_id}' and re-indexed hash tables.", "success")
            return redirect(url_for("items"))

        return render_template("report.html", item=item, today=date.today().isoformat())

    @app.route("/items/<item_id>/delete", methods=["POST"])
    def delete_item(item_id: str):
        removed = engine.delete_item(item_id)
        if removed is None:
            flash(f"Item '{item_id}' could not be found.", "error")
        else:
            flash(
                f"Deleted '{removed.name}' ({removed.item_id}) and pushed onto Undo Stack (LIFO).",
                "info",
            )
        return redirect(url_for("items"))

    @app.route("/matches")
    def matches():
        selected_id = request.args.get("item_id", "").strip()
        lost_items = [r for r in engine.get_all_items() if r.report_type == "lost"]

        if selected_id:
            selected_item = engine.get_item(selected_id)
            suggestions = engine.get_matches_for_item(selected_id)
        else:
            selected_item = None
            suggestions = engine.get_all_match_suggestions()

        return render_template(
            "matches.html",
            lost_items=lost_items,
            selected_item=selected_item,
            suggestions=suggestions,
            disclaimer=MATCH_DISCLAIMER,
            category_stats=engine.category_found_index.stats(),
        )

    @app.route("/claims", methods=["GET", "POST"])
    def claims():
        if request.method == "POST":
            item_id = request.form.get("item_id", "").strip()
            claimant_alias = request.form.get("claimant_alias", "").strip()
            proof_note = request.form.get("proof_note", "").strip()
            try:
                claim = engine.submit_claim(item_id, claimant_alias, proof_note)
                flash(
                    f"Claim {claim.claim_id} enqueued (FIFO) for verification.",
                    "success",
                )
            except ValueError as exc:
                flash(str(exc), "error")
            return redirect(url_for("claims"))

        found_items = [
            r for r in engine.get_all_items() if r.report_type == "found" and r.status != "returned"
        ]
        pending_claims = engine.get_pending_claims()
        processed_claims = engine.get_processed_claims()
        return render_template(
            "claims.html",
            found_items=found_items,
            pending_claims=pending_claims,
            processed_claims=processed_claims,
        )

    @app.route("/reviewer/login", methods=["POST"])
    def reviewer_login():
        passcode = request.form.get("passcode", "")
        if passcode == app.config["REVIEWER_PASSCODE"]:
            session["is_reviewer"] = True
            flash("Signed in as campus reviewer.", "success")
        else:
            flash("Invalid reviewer passcode.", "error")
        return redirect(url_for("claims"))

    @app.route("/reviewer/logout", methods=["POST"])
    def reviewer_logout():
        session.pop("is_reviewer", None)
        flash("Signed out of reviewer mode.", "info")
        return redirect(url_for("claims"))

    @app.route("/claims/process", methods=["POST"])
    @reviewer_required
    def process_claim():
        decision = request.form.get("decision", "rejected")
        reviewer_note = request.form.get("reviewer_note", "")
        try:
            claim = engine.process_next_claim(decision=decision, reviewer_note=reviewer_note)
            if claim is None:
                flash("Claim queue is empty — nothing to process.", "warning")
            else:
                flash(
                    f"Dequeued {claim.claim_id} (FIFO) and marked as {claim.status.upper()}.",
                    "success",
                )
        except ValueError as exc:
            flash(str(exc), "error")
        return redirect(url_for("claims"))

    @app.route("/undo")
    def undo_page():
        stack_items = engine.get_deleted_stack()
        return render_template("undo.html", stack_items=stack_items)

    @app.route("/undo/restore", methods=["POST"])
    def undo_restore():
        restored = engine.undo_last_delete()
        if restored is None:
            flash("Undo stack is empty — no deleted records to restore.", "warning")
        else:
            flash(
                f"Restored '{restored.name}' ({restored.item_id}) via LIFO pop and updated all indexes.",
                "success",
            )
        return redirect(url_for("undo_page"))

    @app.route("/performance")
    def performance():
        results = run_benchmarks([50, 100, 500])
        return render_template(
            "performance.html",
            results=results,
            dsa_stats=engine.dashboard_stats()["dsa_stats"],
        )

    # ---------------- JSON API Endpoints ----------------

    @app.route("/api/items")
    def api_items():
        return jsonify([r.to_dict() for r in engine.get_all_items()])

    @app.route("/api/search")
    def api_search():
        q = request.args.get("q", "")
        field = request.args.get("field", "name")
        items, metrics = engine.search_linear(q, field=field)
        return jsonify({"metrics": metrics, "results": [r.to_dict() for r in items]})

    @app.route("/api/lookup")
    def api_lookup():
        key = request.args.get("key", "")
        mode = request.args.get("mode", "id")
        items, metrics = engine.lookup_hash(key, mode=mode)
        return jsonify({"metrics": metrics, "results": [r.to_dict() for r in items]})

    @app.route("/api/sort")
    def api_sort():
        sort_by = request.args.get("sort_by", "name")
        order = request.args.get("order", "asc")
        res = engine.sort_items(sort_by=sort_by, algorithm="compare", descending=(order == "desc"))
        return jsonify(
            {
                "identical": res["identical"],
                "bubble": res["bubble"],
                "insertion": res["insertion"],
                "items": [r.to_dict() for r in res["items"]],
            }
        )

    @app.route("/api/benchmark")
    def api_benchmark():
        return jsonify(run_benchmarks([50, 100, 500]))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=Config.DEBUG, host="0.0.0.0", port=5000)
