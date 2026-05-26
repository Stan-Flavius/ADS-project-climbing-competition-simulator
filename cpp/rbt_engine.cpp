#include <iostream>
#include <sstream>
#include <string>
#include <climits>
using namespace std;

struct RBNode {
    int key;
    int competitor_id;
    RBNode *p, *left, *right;
    enum color { RED, BLACK } col;

    static RBNode *Nil;

    RBNode(int k = 0, int cid = -1)
        : key(k), competitor_id(cid), p(nullptr), left(nullptr), right(nullptr), col(BLACK) {}
};

RBNode *RBNode::Nil = new RBNode(0, -1);

struct RBTree {
    RBNode *root;

    RBTree() { root = RBNode::Nil; }
    ~RBTree() { deleteTree(root); }

    void deleteTree(RBNode *n) {
        if (n == RBNode::Nil || !n) return;
        deleteTree(n->left);
        deleteTree(n->right);
        delete n;
    }

    bool isNil(RBNode *n) { return n == RBNode::Nil; }

    void LeftRotate(RBNode *x) {
        RBNode *y = x->right;
        x->right = y->left;
        if (!isNil(y->left)) y->left->p = x;
        y->p = x->p;
        if (isNil(x->p)) root = y;
        else if (x == x->p->left) x->p->left = y;
        else x->p->right = y;
        y->left = x;
        x->p = y;
    }

    void RightRotate(RBNode *y) {
        RBNode *x = y->left;
        y->left = x->right;
        if (!isNil(x->right)) x->right->p = y;
        x->p = y->p;
        if (isNil(y->p)) root = x;
        else if (y == y->p->left) y->p->left = x;
        else y->p->right = x;
        x->right = y;
        y->p = x;
    }

    RBNode *minimum(RBNode *w) {
        while (!isNil(w->left)) w = w->left;
        return w;
    }

    RBNode *maximum(RBNode *w) {
        while (!isNil(w->right)) w = w->right;
        return w;
    }

    RBNode *successor(RBNode *w) {
        if (!isNil(w->right)) return minimum(w->right);
        RBNode *y = w->p;
        while (!isNil(y) && w == y->right) { w = y; y = w->p; }
        return y;
    }

    RBNode *search(RBNode *w, int key, int cid) {
        if (isNil(w)) return RBNode::Nil;
        if (w->key == key && w->competitor_id == cid) return w;
        if (key < w->key) return search(w->left, key, cid);
        if (key > w->key) return search(w->right, key, cid);
        RBNode *found = search(w->left, key, cid);
        if (!isNil(found)) return found;
        return search(w->right, key, cid);
    }

    void RBInsertFixup(RBNode *z) {
        while (z->p->col == RBNode::RED) {
            if (z->p == z->p->p->left) {
                RBNode *y = z->p->p->right;
                if (y->col == RBNode::RED) {
                    z->p->col = RBNode::BLACK;
                    y->col = RBNode::BLACK;
                    z->p->p->col = RBNode::RED;
                    z = z->p->p;
                } else {
                    if (z == z->p->right) { z = z->p; LeftRotate(z); }
                    z->p->col = RBNode::BLACK;
                    z->p->p->col = RBNode::RED;
                    RightRotate(z->p->p);
                }
            } else {
                RBNode *y = z->p->p->left;
                if (y->col == RBNode::RED) {
                    z->p->col = RBNode::BLACK;
                    y->col = RBNode::BLACK;
                    z->p->p->col = RBNode::RED;
                    z = z->p->p;
                } else {
                    if (z == z->p->left) { z = z->p; RightRotate(z); }
                    z->p->col = RBNode::BLACK;
                    z->p->p->col = RBNode::RED;
                    LeftRotate(z->p->p);
                }
            }
        }
        root->col = RBNode::BLACK;
    }

    void RBInsert(int key, int cid) {
        RBNode *z = new RBNode(key, cid);
        RBNode *y = RBNode::Nil, *x = root;
        while (!isNil(x)) { y = x; x = (z->key < x->key) ? x->left : x->right; }
        z->p = y;
        if (isNil(y)) root = z;
        else if (z->key < y->key) y->left = z;
        else y->right = z;
        z->left = z->right = RBNode::Nil;
        z->col = RBNode::RED;
        RBInsertFixup(z);
    }

    void RBDeleteFixup(RBNode *x) {
        RBNode *w;
        while (x != root && x->col == RBNode::BLACK) {
            if (x == x->p->left) {
                w = x->p->right;
                if (w->col == RBNode::RED) { w->col = RBNode::BLACK; x->p->col = RBNode::RED; LeftRotate(x->p); w = x->p->right; }
                if (w->left->col == RBNode::BLACK && w->right->col == RBNode::BLACK) { w->col = RBNode::RED; x = x->p; }
                else {
                    if (w->right->col == RBNode::BLACK) { w->left->col = RBNode::BLACK; w->col = RBNode::RED; RightRotate(w); w = x->p->right; }
                    w->col = x->p->col; x->p->col = RBNode::BLACK; w->right->col = RBNode::BLACK; LeftRotate(x->p); x = root;
                }
            } else {
                w = x->p->left;
                if (w->col == RBNode::RED) { w->col = RBNode::BLACK; x->p->col = RBNode::RED; RightRotate(x->p); w = x->p->left; }
                if (w->right->col == RBNode::BLACK && w->left->col == RBNode::BLACK) { w->col = RBNode::RED; x = x->p; }
                else {
                    if (w->left->col == RBNode::BLACK) { w->right->col = RBNode::BLACK; w->col = RBNode::RED; LeftRotate(w); w = x->p->left; }
                    w->col = x->p->col; x->p->col = RBNode::BLACK; w->left->col = RBNode::BLACK; RightRotate(x->p); x = root;
                }
            }
        }
        x->col = RBNode::BLACK;
    }

    void del(RBNode *z) {
        RBNode *y = (isNil(z->left) || isNil(z->right)) ? z : successor(z);
        RBNode *x = !isNil(y->left) ? y->left : y->right;
        x->p = y->p;
        if (isNil(y->p)) root = x;
        else if (y == y->p->left) y->p->left = x;
        else y->p->right = x;
        if (y != z) { z->key = y->key; z->competitor_id = y->competitor_id; }
        if (y->col == RBNode::BLACK) RBDeleteFixup(x);
        delete y;
    }

    string nodeToJson(RBNode *n) {
        if (isNil(n)) return "null";
        ostringstream oss;
        oss << "{\"key\":" << n->key
            << ",\"competitor_id\":" << n->competitor_id
            << ",\"color\":\"" << (n->col == RBNode::RED ? "red" : "black") << "\""
            << ",\"left\":" << nodeToJson(n->left)
            << ",\"right\":" << nodeToJson(n->right)
            << "}";
        return oss.str();
    }

    void inorderArr(RBNode *n, ostringstream &oss, bool &first) {
        if (isNil(n)) return;
        inorderArr(n->left, oss, first);
        if (!first) oss << ",";
        oss << "{\"key\":" << n->key << ",\"competitor_id\":" << n->competitor_id << ",\"color\":\"" << (n->col == RBNode::RED ? "red" : "black") << "\"}";
        first = false;
        inorderArr(n->right, oss, first);
    }
};

string extractField(const string &json, const string &key) {
    string search = "\"" + key + "\":";
    size_t pos = json.find(search);
    if (pos == string::npos) return "";
    pos += search.size();
    while (pos < json.size() && json[pos] == ' ') pos++;
    if (json[pos] == '"') {
        size_t end = json.find('"', pos + 1);
        return json.substr(pos + 1, end - pos - 1);
    }
    size_t end = pos;
    while (end < json.size() && json[end] != ',' && json[end] != '}') end++;
    string val = json.substr(pos, end - pos);
    while (!val.empty() && (val.back() == ' ' || val.back() == '\r')) val.pop_back();
    return val;
}

int main() {
    RBTree tree;
    string line;
    cout << "{\"status\":\"ready\"}" << endl;

    while (getline(cin, line)) {
        if (line.empty()) continue;
        string cmd = extractField(line, "cmd");

        if (cmd == "exit") {
            cout << "{\"status\":\"ok\"}" << endl;
            break;
        } else if (cmd == "insert") {
            int key = stoi(extractField(line, "key"));
            int cid = stoi(extractField(line, "competitor_id"));
            tree.RBInsert(key, cid);
            cout << "{\"status\":\"ok\",\"tree\":" << tree.nodeToJson(tree.root) << "}" << endl;
        } else if (cmd == "delete") {
            int key = stoi(extractField(line, "key"));
            int cid = stoi(extractField(line, "competitor_id"));
            RBNode *n = tree.search(tree.root, key, cid);
            if (!tree.isNil(n)) {
                tree.del(n);
                cout << "{\"status\":\"ok\",\"tree\":" << tree.nodeToJson(tree.root) << "}" << endl;
            } else {
                cout << "{\"status\":\"error\",\"msg\":\"Node not found\"}" << endl;
            }
        } else if (cmd == "maximum") {
            if (tree.isNil(tree.root)) {
                cout << "{\"status\":\"ok\",\"found\":false}" << endl;
            } else {
                RBNode *m = tree.maximum(tree.root);
                cout << "{\"status\":\"ok\",\"found\":true,\"key\":" << m->key << ",\"competitor_id\":" << m->competitor_id << "}" << endl;
            }
        } else if (cmd == "inorder") {
            ostringstream oss;
            oss << "[";
            bool first = true;
            tree.inorderArr(tree.root, oss, first);
            oss << "]";
            cout << "{\"status\":\"ok\",\"leaderboard\":" << oss.str() << "}" << endl;
        } else if (cmd == "dump") {
            cout << "{\"status\":\"ok\",\"tree\":" << tree.nodeToJson(tree.root) << "}" << endl;
        } else {
            cout << "{\"status\":\"error\",\"msg\":\"Unknown command\"}" << endl;
        }
        cout.flush();
    }
    return 0;
}
