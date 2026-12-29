import java.io.*;
import java.util.*;

public class Main {
    static class Node {
        int val;
        Node next;

        Node(int val) {
            this.val = val;
        }
    }

    static Node reverseGroups(Node head, int k) {
        //@ start
        Node dummy = new Node(0);
        dummy.next = head;
        Node before = dummy;
        while (true) {
            //@ count
            Node last = before;
            for (int i = 0; i < k; i++) {
                last = last.next;
                if (last == null) return dummy.next;
            }
            //@ first
            Node tail = before.next;
            while (before.next != last) {
                //@ move
                Node moved = tail.next;
                tail.next = moved.next;
                moved.next = before.next;
                before.next = moved;
            //@ -
            }
            //@ next
            before = tail;
        //@ -
        }
    }

    //@ io
    static Node readList(BufferedReader in) throws IOException {
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        Node start = new Node(0), tail = start;
        for (int i = 0; i < n; i++) {
            tail.next = new Node(Integer.parseInt(tokens.nextToken()));
            tail = tail.next;
        }
        return start.next;
    }
    //@ -

    //@ io
    static void printList(Node node) {
        StringBuilder out = new StringBuilder();
        for (; node != null; node = node.next) out.append(node.val).append(" ");
        System.out.println(out);
    }
    //@ -

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        Node head = readList(in);
        int k = Integer.parseInt(in.readLine().trim());
        printList(reverseGroups(head, k));
    //@ -
    }
}
