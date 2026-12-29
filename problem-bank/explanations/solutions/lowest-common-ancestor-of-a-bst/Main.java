import java.io.*;
import java.util.*;

public class Main {
    static class Node {
        int val;
        Node left, right;

        Node(int val) {
            this.val = val;
        }
    }

    static int meeting(Node node, int p, int q) {
        while (true) {
            //@ left
            if (p < node.val && q < node.val) {
                node = node.left;
            //@ right
            } else if (p > node.val && q > node.val) {
                node = node.right;
            //@ split
            } else {
                return node.val;
            }
        //@ -
        }
    }

    //@ io
    static Node readTree(BufferedReader in) throws IOException {
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        List<Node> parents = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            String token = tokens.nextToken();
            Node node = token.equals("null") ? null : new Node(Integer.parseInt(token));
            if (i > 0) {
                Node parent = parents.get((i - 1) / 2);
                if (i % 2 == 1) parent.left = node;
                else parent.right = node;
            }
            if (node != null) parents.add(node);
        }
        return parents.get(0);
    }
    //@ -

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        Node root = readTree(in);
        int p = Integer.parseInt(in.readLine().trim());
        int q = Integer.parseInt(in.readLine().trim());
        System.out.println(meeting(root, p, q));
    //@ -
    }
}
