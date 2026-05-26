#include <iostream>
#include <sstream>
#include <string>
#include <vector>
#include <climits>
using namespace std;

struct Node {
    int key;
    int competitor_id;
    int degree;
    Node *parent, *child, *sibling;
    Node(int k, int cid) : key(k), competitor_id(cid), degree(0), parent(nullptr), child(nullptr), sibling(nullptr) {}
};

struct BinomialHeap {
    Node *head;
    BinomialHeap() : head(nullptr) {}
    ~BinomialHeap() { deleteTree(head); }

    void deleteTree(Node *n) {
        if (!n) return;
        deleteTree(n->child);
        deleteTree(n->sibling);
        delete n;
    }

    Node *search(Node *n, int k) {
        if (!n) return nullptr;
        if (n->key == k) return n;
        Node *found = search(n->child, k);
        if (found) return found;
        return search(n->sibling, k);
    }

    void link(Node *y, Node *z) {
        y->parent = z;
        y->sibling = z->child;
        z->child = y;
        z->degree++;
    }

    Node *mergeHeaps(BinomialHeap *h1, BinomialHeap *h2) {
        Node *a = h1 ? h1->head : nullptr;
        Node *b = h2 ? h2->head : nullptr;
        if (!a) return b;
        if (!b) return a;
        Node *mergedHead = nullptr;
        Node **tail = &mergedHead;
        while (a && b) {
            if (a->degree <= b->degree) { *tail = a; a = a->sibling; }
            else { *tail = b; b = b->sibling; }
            tail = &((*tail)->sibling);
        }
        *tail = a ? a : b;
        return mergedHead;
    }

    Node *unionHeaps(BinomialHeap *h1, BinomialHeap *h2) {
        BinomialHeap *h = new BinomialHeap();
        h->head = mergeHeaps(h1, h2);
        if (!h->head) { delete h; return nullptr; }
        Node *prevX = nullptr, *x = h->head, *nextX = x->sibling;
        while (nextX) {
            if (x->degree != nextX->degree ||
               (nextX->sibling && nextX->sibling->degree == x->degree)) {
                prevX = x; x = nextX;
            } else if (x->key <= nextX->key) {
                x->sibling = nextX->sibling;
                link(nextX, x);
            } else {
                if (!prevX) h->head = nextX;
                else prevX->sibling = nextX;
                link(x, nextX);
                x = nextX;
            }
            nextX = x->sibling;
        }
        Node *finalHead = h->head;
        h->head = nullptr;
        delete h;
        return finalHead;
    }

    void insert(int k, int cid) {
        Node *x = new Node(k, cid);
        BinomialHeap *hPrime = new BinomialHeap();
        hPrime->head = x;
        BinomialHeap *cur = new BinomialHeap();
        cur->head = this->head;
        this->head = unionHeaps(cur, hPrime);
        cur->head = nullptr;
        hPrime->head = nullptr;
        delete cur;
        delete hPrime;
    }

    Node *minimum() {
        Node *y = nullptr, *x = head;
        int minVal = INT_MAX;
        while (x) {
            if (x->key < minVal) { minVal = x->key; y = x; }
            x = x->sibling;
        }
        return y;
    }

    pair<int,int> extractMin() {
        if (!head) return {-1, -1};
        Node *minNode = head, *minPrev = nullptr;
        Node *next = head->sibling, *prev = head;
        while (next) {
            if (next->key < minNode->key) { minNode = next; minPrev = prev; }
            prev = next; next = next->sibling;
        }
        if (!minPrev) head = minNode->sibling;
        else minPrev->sibling = minNode->sibling;

        Node *child = minNode->child;
        Node *reversedHead = nullptr;
        while (child) {
            Node *sib = child->sibling;
            child->sibling = reversedHead;
            child->parent = nullptr;
            reversedHead = child;
            child = sib;
        }
        BinomialHeap *hPrime = new BinomialHeap();
        hPrime->head = reversedHead;
        BinomialHeap *cur = new BinomialHeap();
        cur->head = this->head;
        this->head = unionHeaps(cur, hPrime);
        cur->head = nullptr;
        hPrime->head = nullptr;
        delete cur;
        delete hPrime;

        pair<int,int> result = {minNode->key, minNode->competitor_id};
        delete minNode;
        return result;
    }

    string treeToJson(Node *n) {
        if (!n) return "null";
        ostringstream oss;
        oss << "{\"key\":" << n->key
            << ",\"cid\":" << n->competitor_id
            << ",\"degree\":" << n->degree
            << ",\"children\":[";
        Node *c = n->child;
        bool first = true;
        while (c) {
            if (!first) oss << ",";
            oss << treeToJson(c);
            first = false;
            c = c->sibling;
        }
        oss << "]}";
        return oss.str();
    }

    string dumpJson() {
        ostringstream oss;
        oss << "[";
        Node *x = head;
        bool first = true;
        while (x) {
            if (!first) oss << ",";
            oss << treeToJson(x);
            first = false;
            x = x->sibling;
        }
        oss << "]";
        return oss.str();
    }
};

string extractField(const string &json, const string &key) {
    string s = "\"" + key + "\":";
    size_t pos = json.find(s);
    if (pos == string::npos) return "";
    pos += s.size();
    while (pos < json.size() && json[pos] == ' ') pos++;
    if (json[pos] == '"') {
        size_t end = json.find('"', pos + 1);
        return json.substr(pos + 1, end - pos - 1);
    }
    size_t end = pos;
    while (end < json.size() && json[end] != ',' && json[end] != '}' && json[end] != ']') end++;
    string val = json.substr(pos, end - pos);
    while (!val.empty() && (val.back() == ' ' || val.back() == '\r')) val.pop_back();
    return val;
}

vector<pair<int,int>> parseOtherArray(const string &json) {
    vector<pair<int,int>> result;
    size_t pos = json.find("\"other\":");
    if (pos == string::npos) return result;
    pos += 8;
    while (pos < json.size() && (json[pos] == ' ' || json[pos] == '\t')) pos++;
    if (pos >= json.size() || json[pos] != '[') return result;
    pos++;
    while (pos < json.size()) {
        size_t obj_start = json.find('{', pos);
        if (obj_start == string::npos) break;
        size_t obj_end = json.find('}', obj_start);
        if (obj_end == string::npos) break;
        string obj = json.substr(obj_start, obj_end - obj_start + 1);
        string ks = extractField(obj, "key");
        string cs = extractField(obj, "cid");
        if (!ks.empty() && !cs.empty()) {
            result.push_back({stoi(ks), stoi(cs)});
        }
        pos = obj_end + 1;
        while (pos < json.size() && (json[pos] == ' ' || json[pos] == ',')) pos++;
        if (pos < json.size() && json[pos] == ']') break;
    }
    return result;
}

int main() {
    BinomialHeap heap;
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
            heap.insert(key, cid);
            cout << "{\"status\":\"ok\",\"heap\":" << heap.dumpJson() << "}" << endl;
        } else if (cmd == "extract_min") {
            if (!heap.head) {
                cout << "{\"status\":\"error\",\"msg\":\"Heap is empty\"}" << endl;
            } else {
                auto [key, cid] = heap.extractMin();
                cout << "{\"status\":\"ok\",\"key\":" << key << ",\"competitor_id\":" << cid
                     << ",\"heap\":" << heap.dumpJson() << "}" << endl;
            }
        } else if (cmd == "minimum") {
            Node *m = heap.minimum();
            if (!m) cout << "{\"status\":\"error\",\"msg\":\"Heap is empty\"}" << endl;
            else cout << "{\"status\":\"ok\",\"key\":" << m->key << ",\"competitor_id\":" << m->competitor_id << "}" << endl;
        } else if (cmd == "dump") {
            cout << "{\"status\":\"ok\",\"heap\":" << heap.dumpJson() << "}" << endl;
        } else if (cmd == "merge") {
            auto items = parseOtherArray(line);
            for (auto [k, c] : items) heap.insert(k, c);
            cout << "{\"status\":\"ok\",\"heap\":" << heap.dumpJson() << "}" << endl;
        } else {
            cout << "{\"status\":\"error\",\"msg\":\"Unknown command\"}" << endl;
        }
        cout.flush();
    }
    return 0;
}
