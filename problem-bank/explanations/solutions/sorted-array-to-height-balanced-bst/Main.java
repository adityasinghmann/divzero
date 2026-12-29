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

    static Node build(int[] nums, int low, int high) {
        //@ empty
        if (low > high) return null;
        //@ middle
        int middle = (low + high) / 2;
        Node node = new Node(nums[middle]);
        //@ below
        node.left = build(nums, low, middle - 1);
        node.right = build(nums, middle + 1, high);
        //@ up
        return node;
    //@ -
    }

    //@ io
    static void printTree(Node root) {
        StringBuilder line = new StringBuilder(), nulls = new StringBuilder();
        List<Node> row = new ArrayList<>();
        row.add(root);
        for (int i = 0; i < row.size(); i++) {
            Node node = row.get(i);
            if (node == null) {
                nulls.append("null ");
                continue;
            }
            line.append(nulls).append(node.val).append(" ");
            nulls.setLength(0);
            row.add(node.left);
            row.add(node.right);
        }
        System.out.println(root == null ? "EMPTY" : line);
    }
    //@ -

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        printTree(build(nums, 0, n - 1));
    //@ -
    }
}
