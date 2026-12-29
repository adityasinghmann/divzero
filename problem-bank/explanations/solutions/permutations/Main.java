import java.io.*;
import java.util.*;

public class Main {
    static void extend(int[] nums, boolean[] used, List<Integer> chosen,
                       List<List<Integer>> out) {
        //@ full
        if (chosen.size() == nums.length) {
            out.add(new ArrayList<>(chosen));
            return;
        }
        //@ loop
        for (int i = 0; i < nums.length; i++) {
            if (used[i]) continue;
            //@ choose
            used[i] = true;
            chosen.add(nums[i]);
            //@ deeper
            extend(nums, used, chosen, out);
            //@ undo
            chosen.remove(chosen.size() - 1);
            used[i] = false;
        //@ -
        }
    }

    static List<List<Integer>> permutations(int[] nums) {
        //@ start
        Arrays.sort(nums);
        List<List<Integer>> out = new ArrayList<>();
        extend(nums, new boolean[nums.length], new ArrayList<>(), out);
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
        StringBuilder out = new StringBuilder();
        for (List<Integer> line : permutations(nums)) {
            StringJoiner row = new StringJoiner(" ");
            for (int x : line) row.add(String.valueOf(x));
            out.append(row).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
