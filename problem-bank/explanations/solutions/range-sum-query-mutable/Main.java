import java.io.*;
import java.util.*;

public class Main {
    static void add(long[] tree, int i, long change) {
        //@ add
        for (i++; i < tree.length; i += i & -i) tree[i] += change;
    //@ -
    }

    static long prefix(long[] tree, int count) {
        //@ prefix
        long total = 0;
        for (int i = count; i > 0; i -= i & -i) total += tree[i];
        return total;
    //@ -
    }

    static List<Long> run(int[] nums, String[][] ops) {
        //@ start
        int n = nums.length;
        long[] tree = new long[n + 1];  // places are counted from 1
        List<Long> out = new ArrayList<>();
        //@ build
        for (int i = 0; i < n; i++) add(tree, i, nums[i]);
        for (String[] op : ops) {
            int x = Integer.parseInt(op[1]), y = Integer.parseInt(op[2]);
            //@ set
            if (op[0].equals("set")) {
                add(tree, x, (long) y - nums[x]);
                nums[x] = y;
            //@ sum
            } else {
                out.add(prefix(tree, y + 1) - prefix(tree, x));
            }
        //@ -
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
        for (long answer : run(nums, ops)) out.append(answer).append("\n");
        System.out.print(out);
    //@ -
    }
}
