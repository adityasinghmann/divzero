#include <iostream>
using namespace std;

struct Node {
    int val;
    Node* next = nullptr;
};

Node* merge(Node* a, Node* b) {
    //@ empty
    Node dummy{0};
    Node* tail = &dummy;
    while (a && b) {
        //@ take
        if (a->val <= b->val) {
            tail->next = a;
            a = a->next;
        } else {
            tail->next = b;
            b = b->next;
        }
        tail = tail->next;
    //@ -
    }
    //@ rest
    tail->next = a ? a : b;
    return dummy.next;
//@ -
}

Node* sortList(Node* head) {
    //@ small
    if (!head->next) return head;
    //@ split
    Node *slow = head, *fast = head->next;
    while (fast && fast->next) {
        slow = slow->next;
        fast = fast->next->next;
    }
    //@ cut
    Node* second = slow->next;
    slow->next = nullptr;
    //@ halves
    Node* a = sortList(head);
    Node* b = sortList(second);
    //@ join
    return merge(a, b);
//@ -
}

//@ io
Node* readList() {
    int n;
    cin >> n;
    Node start{0}, *tail = &start;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        tail = tail->next = new Node{x};
    }
    return start.next;
}
//@ -

//@ io
void printList(Node* node) {
    for (; node; node = node->next) cout << node->val << " ";
    cout << "\n";
}
//@ -

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    printList(sortList(readList()));
//@ -
}
