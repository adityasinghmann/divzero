import java.io.*;
import java.util.*;

public class Main {
    static List<Integer> run(int[] nums, String[][] ops) {
        //@ start
        int size = 1;
        while (size < nums.length) size *= 2;
        int[] tree = new int[2 * size];
        Arrays.fill(tree, Integer.MAX_VALUE);
        System.arraycopy(nums, 0, tree, size, nums.length);
        List<Integer> out = new ArrayList<>();
        //@ build
        for (int i = size - 1; i > 0; i--) {
            tree[i] = Math.min(tree[2 * i], tree[2 * i + 1]);
        }
        for (String[] op : ops) {
            int x = Integer.parseInt(op[1]), y = Integer.parseInt(op[2]);
            if (op[0].equals("set")) {
                //@ set
                int i = x + size;
                tree[i] = y;
                while (i > 1) {
                    //@ climb
                    i /= 2;
                    tree[i] = Math.min(tree[2 * i], tree[2 * i + 1]);
                //@ -
                }
            } else {
                //@ query
                int best = Integer.MAX_VALUE;
                int left = x + size, right = y + size + 1;
                while (left < right) {
                    //@ left
                    if (left % 2 == 1) best = Math.min(best, tree[left++]);
                    //@ right
                    if (right % 2 == 1) best = Math.min(best, tree[--right]);
                    //@ up
                    left /= 2;
                    right /= 2;
                //@ -
                }
                //@ answer
                out.add(best);
            //@ -
            }
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        int count = Integer.parseInt(in.readLine().trim());
        String[][] ops = new String[count][];
        for (int i = 0; i < count; i++) ops[i] = in.readLine().trim().split(" ");
        StringBuilder out = new StringBuilder();
        for (int answer : run(nums, ops)) out.append(answer).append("\n");
        System.out.print(out);
    //@ -
    }
}
