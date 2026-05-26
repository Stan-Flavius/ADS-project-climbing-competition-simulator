#include <iostream>
#include <sstream>
#include <string>
#include <map>
using namespace std;

struct Athlete {
    string name;
    string category;
    string team;
};

struct Nod {
    int key;
    Athlete data;
    Nod *stanga, *dreapta, *parent;
    Nod(int k, Athlete a) : key(k), data(a), stanga(nullptr), dreapta(nullptr), parent(nullptr) {}
};

struct BST {
    Nod *root;
    BST() : root(nullptr) {}
    ~BST() { deleteTree(root); }

    void deleteTree(Nod *n) {
        if (!n) return;
        deleteTree(n->stanga);
        deleteTree(n->dreapta);
        delete n;
    }

    Nod *search(Nod *n, int k) {
        if (!n || n->key == k) return n;
        return search(k < n->key ? n->stanga : n->dreapta, k);
    }

    Nod *minimum(Nod *n) {
        while (n && n->stanga) n = n->stanga;
        return n;
    }

    void insert(int k, Athlete a) {
        Nod *y = nullptr, *x = root, *z = new Nod(k, a);
        while (x) { y = x; x = k < x->key ? x->stanga : x->dreapta; }
        z->parent = y;
        if (!y) root = z;
        else if (k < y->key) y->stanga = z;
        else y->dreapta = z;
    }

    void transplant(Nod *u, Nod *v) {
        if (!u->parent) root = v;
        else if (u == u->parent->stanga) u->parent->stanga = v;
        else u->parent->dreapta = v;
        if (v) v->parent = u->parent;
    }

    void del(Nod *z) {
        if (!z->stanga) transplant(z, z->dreapta);
        else if (!z->dreapta) transplant(z, z->stanga);
        else {
            Nod *y = minimum(z->dreapta);
            if (y->parent != z) {
                transplant(y, y->dreapta);
                y->dreapta = z->dreapta;
                y->dreapta->parent = y;
            }
            transplant(z, y);
            y->stanga = z->stanga;
            y->stanga->parent = y;
        }
        z->stanga = z->dreapta = nullptr;
        delete z;
    }

    string nodeToJson(Nod *n) {
        if (!n) return "null";
        ostringstream oss;
        oss << "{\"key\":" << n->key
            << ",\"name\":\"" << n->data.name << "\""
            << ",\"category\":\"" << n->data.category << "\""
            << ",\"team\":\"" << n->data.team << "\""
            << ",\"left\":" << nodeToJson(n->stanga)
            << ",\"right\":" << nodeToJson(n->dreapta)
            << "}";
        return oss.str();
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
    return json.substr(pos, end - pos);
}

int main() {
    BST tree;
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
            Athlete a;
            a.name = extractField(line, "name");
            a.category = extractField(line, "category");
            a.team = extractField(line, "team");
            tree.insert(key, a);
            cout << "{\"status\":\"ok\",\"tree\":" << tree.nodeToJson(tree.root) << "}" << endl;
        } else if (cmd == "delete") {
            int key = stoi(extractField(line, "key"));
            Nod *n = tree.search(tree.root, key);
            if (n) {
                tree.del(n);
                cout << "{\"status\":\"ok\",\"tree\":" << tree.nodeToJson(tree.root) << "}" << endl;
            } else {
                cout << "{\"status\":\"error\",\"msg\":\"Node not found\"}" << endl;
            }
        } else if (cmd == "search") {
            int key = stoi(extractField(line, "key"));
            Nod *n = tree.search(tree.root, key);
            if (n) {
                cout << "{\"status\":\"ok\",\"found\":true,\"key\":" << n->key
                     << ",\"name\":\"" << n->data.name << "\""
                     << ",\"category\":\"" << n->data.category << "\""
                     << ",\"team\":\"" << n->data.team << "\"}" << endl;
            } else {
                cout << "{\"status\":\"ok\",\"found\":false}" << endl;
            }
        } else if (cmd == "dump") {
            cout << "{\"status\":\"ok\",\"tree\":" << tree.nodeToJson(tree.root) << "}" << endl;
        } else {
            cout << "{\"status\":\"error\",\"msg\":\"Unknown command\"}" << endl;
        }
        cout.flush();
    }
    return 0;
}
