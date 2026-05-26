import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from matplotlib.figure import Figure
from matplotlib.axes import Axes


COLORS = {
    "bg":        "#0d1117",
    "panel":     "#161b22",
    "bst_node":  "#3b82f6",
    "bst_edge":  "#60a5fa",
    "rbt_red":   "#ef4444",
    "rbt_black": "#374151",
    "rbt_edge":  "#6b7280",
    "heap_node": "#8b5cf6",
    "heap_edge": "#a78bfa",
    "text":      "#f0f6fc",
    "highlight": "#fbbf24",
}


def _inorder_layout_bst(node, depth, counter, positions, edges, parent):
    if node is None:
        return
    key = node["key"]
    uid = f"{key}_{id(node)}"
    _inorder_layout_bst(node.get("left"), depth + 1, counter, positions, edges, None)
    positions[uid] = (counter[0], -depth)
    counter[0] += 1
    if parent is not None:
        edges.append((parent, uid))
    _inorder_layout_bst(node.get("right"), depth + 1, counter, positions, edges, uid)


def _assign_positions_bst(node):
    positions, edges = {}, []
    if node is None:
        return positions, edges
    _inorder_layout_bst(node, 0, [0], positions, edges, None)
    _fix_parent_edges(node, positions, edges)
    return positions, edges


def _fix_parent_edges(node, positions, edges):
    if node is None:
        return
    uid = _bst_uid(node)
    for child_key in ("left", "right"):
        child = node.get(child_key)
        if child:
            cuid = _bst_uid(child)
            if (uid, cuid) not in edges and (cuid, uid) not in edges:
                edges.append((uid, cuid))
            _fix_parent_edges(child, positions, edges)


def _bst_uid(node):
    return f"{node['key']}_{id(node)}"


def _inorder_layout_rbt(node, depth, counter, positions, edges, colors, parent, is_nil):
    if node is None or is_nil(node):
        return
    uid = f"{node['key']}_{node.get('competitor_id','?')}"
    _inorder_layout_rbt(node.get("left"), depth + 1, counter, positions, edges, colors, None, is_nil)
    positions[uid] = (counter[0], -depth)
    colors[uid] = COLORS["rbt_red"] if node.get("color") == "red" else COLORS["rbt_black"]
    counter[0] += 1
    if parent is not None:
        edges.append((parent, uid))
    _inorder_layout_rbt(node.get("right"), depth + 1, counter, positions, edges, colors, uid, is_nil)


def _rbt_is_nil(node):
    return node is None


def _assign_positions_rbt(node):
    positions, edges, colors = {}, [], {}
    if node is None:
        return positions, edges, colors
    _inorder_layout_rbt(node, 0, [0], positions, edges, colors, None, _rbt_is_nil)
    _fix_parent_edges_rbt(node, positions, edges)
    return positions, edges, colors


def _fix_parent_edges_rbt(node, positions, edges):
    if node is None:
        return
    uid = f"{node['key']}_{node.get('competitor_id','?')}"
    for child_key in ("left", "right"):
        child = node.get(child_key)
        if child:
            cuid = f"{child['key']}_{child.get('competitor_id','?')}"
            if (uid, cuid) not in edges and (cuid, uid) not in edges:
                edges.append((uid, cuid))
            _fix_parent_edges_rbt(child, positions, edges)


def draw_bst(tree_json: dict | None, competitor_names: dict = None) -> Figure:
    fig, ax = plt.subplots(figsize=(7, 5), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])
    ax.axis("off")
    ax.set_title("BST - Competitor Registry", color=COLORS["text"], fontsize=13, fontweight="bold", pad=10)

    if tree_json is None:
        ax.text(0.5, 0.5, "Empty Registry", color="#6b7280", ha="center", va="center",
                fontsize=14, transform=ax.transAxes)
        fig.tight_layout()
        return fig

    pos, edges = _assign_positions_bst(tree_json)
    if not pos:
        ax.text(0.5, 0.5, "Empty Registry", color="#6b7280", ha="center", va="center",
                fontsize=14, transform=ax.transAxes)
        fig.tight_layout()
        return fig

    G = nx.DiGraph()
    G.add_nodes_from(pos.keys())
    G.add_edges_from(edges)

    labels = {}
    for uid in pos:
        key = int(uid.split("_")[0])
        name = (competitor_names or {}).get(key, "")
        labels[uid] = f"#{key}\n{name[:8]}" if name else f"#{key}"

    nx.draw_networkx(
        G, pos=pos, ax=ax,
        labels=labels,
        node_color=COLORS["bst_node"],
        node_size=1400,
        font_color=COLORS["text"],
        font_size=7,
        edge_color=COLORS["bst_edge"],
        arrows=False,
        with_labels=True,
    )
    fig.tight_layout()
    return fig


def draw_rbt(tree_json: dict | None, competitor_names: dict = None) -> Figure:
    fig, ax = plt.subplots(figsize=(7, 5), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])
    ax.axis("off")
    ax.set_title("RBT - Live Leaderboard", color=COLORS["text"], fontsize=13, fontweight="bold", pad=10)

    if tree_json is None:
        ax.text(0.5, 0.5, "Leaderboard Empty", color="#6b7280", ha="center", va="center",
                fontsize=14, transform=ax.transAxes)
        _rbt_legend(ax)
        fig.tight_layout()
        return fig

    pos, edges, node_colors = _assign_positions_rbt(tree_json)
    if not pos:
        ax.text(0.5, 0.5, "Leaderboard Empty", color="#6b7280", ha="center", va="center",
                fontsize=14, transform=ax.transAxes)
        _rbt_legend(ax)
        fig.tight_layout()
        return fig

    G = nx.DiGraph()
    G.add_nodes_from(pos.keys())
    G.add_edges_from(edges)

    color_list = [node_colors.get(n, COLORS["rbt_black"]) for n in G.nodes()]

    labels = {}
    for uid in pos:
        parts = uid.split("_")
        key = int(parts[0])
        cid_str = parts[1] if len(parts) > 1 else "?"
        name = (competitor_names or {}).get(int(cid_str), "") if cid_str.isdigit() else ""
        labels[uid] = f"{key}pts\n{name[:8]}" if name else f"{key}pts"

    nx.draw_networkx(
        G, pos=pos, ax=ax,
        labels=labels,
        node_color=color_list,
        node_size=1400,
        font_color=COLORS["text"],
        font_size=7,
        edge_color=COLORS["rbt_edge"],
        arrows=False,
        with_labels=True,
    )
    _rbt_legend(ax)
    fig.tight_layout()
    return fig


def _rbt_legend(ax: Axes):
    patches = [
        mpatches.Patch(color=COLORS["rbt_red"], label="RED node"),
        mpatches.Patch(color=COLORS["rbt_black"], label="BLACK node"),
    ]
    ax.legend(handles=patches, loc="lower right",
              facecolor=COLORS["panel"], labelcolor=COLORS["text"], fontsize=8)


def draw_heap(heap_json: list, competitor_names: dict = None, problem_id: int = 0) -> Figure:
    fig, ax = plt.subplots(figsize=(7, 5), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])
    ax.axis("off")
    ax.set_title(f"Binomial Heap - Problem {problem_id + 1} Queue",
                 color=COLORS["text"], fontsize=13, fontweight="bold", pad=10)

    if not heap_json:
        ax.text(0.5, 0.5, "Queue Empty", color="#6b7280", ha="center", va="center",
                fontsize=14, transform=ax.transAxes)
        fig.tight_layout()
        return fig

    G = nx.DiGraph()
    pos = {}
    labels = {}
    node_colors = {}
    edge_list = []

    x_offset = 0.0
    tree_roots = []
    for root_node in heap_json:
        if root_node is None:
            continue
        tree_pos = {}
        _layout_binomial(root_node, x_offset, 0.0, tree_pos, labels, edge_list, competitor_names, COLORS["heap_node"], node_colors)
        pos.update(tree_pos)
        if tree_pos:
            max_x = max(v[0] for v in tree_pos.values())
            x_offset = max_x + 2.5
        tree_roots.append(root_node)

    G.add_nodes_from(pos.keys())
    G.add_edges_from(edge_list)

    color_list = [node_colors.get(n, COLORS["heap_node"]) for n in G.nodes()]

    nx.draw_networkx(
        G, pos=pos, ax=ax,
        labels=labels,
        node_color=color_list,
        node_size=1200,
        font_color=COLORS["text"],
        font_size=7,
        edge_color=COLORS["heap_edge"],
        arrows=True,
        arrowsize=10,
        with_labels=True,
    )

    for root_node in heap_json:
        if root_node is None:
            continue
        uid = _node_uid(root_node)
        if uid in pos:
            ax.annotate(f"B{root_node['degree']}",
                        xy=pos[uid], fontsize=8, color=COLORS["highlight"],
                        ha="center", va="bottom",
                        xytext=(0, 14), textcoords="offset points")

    fig.tight_layout()
    return fig


def _node_uid(node: dict) -> str:
    return f"h{node['key']}_{node['cid']}"


def _layout_binomial(node, x, y, pos, labels, edges, competitor_names, default_color, node_colors):
    if node is None:
        return x

    uid = _node_uid(node)
    pos[uid] = (x, y)

    cid = node.get("cid", -1)
    name = (competitor_names or {}).get(cid, "")
    labels[uid] = f"p={node['key']}\n{name[:8]}" if name else f"p={node['key']}"
    node_colors[uid] = default_color

    child_x = x + 1.0
    for child in node.get("children", []):
        if child is None:
            continue
        child_uid = _node_uid(child)
        edges.append((uid, child_uid))
        child_x = _layout_binomial(child, child_x, y - 1.0, pos, labels, edges, competitor_names, default_color, node_colors) + 0.5

    return max(x, child_x - 0.5)
