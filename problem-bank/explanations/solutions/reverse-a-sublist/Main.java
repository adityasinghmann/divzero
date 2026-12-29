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

    static Node reverseBetween(Node head, int left, int right) {
        //@ start
        Node dummy = new Node(0);
        dummy.next = head;
        Node before = dummy;
        //@ walk
        for (int i = 1; i < left; i++) before = before.next;
        Node tail = before.next;
        for (int i = left; i < right; i++) {
            //@ move
            Node moved = tail.next;
            tail.next = moved.next;
            moved.next = before.next;
            before.next = moved;
        //@ -
        }
        //@ done
        return dummy.next;
    //@ -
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
        int left = Integer.parseInt(in.readLine().trim());
        int right = Integer.parseInt(in.readLine().trim());
        printList(reverseBetween(head, left, right));
    //@ -
    }
}
