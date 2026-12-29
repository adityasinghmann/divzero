import java.io.*;
import java.util.*;

public class Main {
    static void extend(int[] nums, int start, int rest, List<Integer> chosen,
                       List<List<Integer>> out) {
        //@ found
        if (rest == 0) {
            out.add(new ArrayList<>(chosen));
            return;
        }
        //@ loop
        for (int i = start; i < nums.length; i++) {
            if (nums[i] > rest) break;
            //@ choose
            chosen.add(nums[i]);
            //@ deeper
            extend(nums, i, rest - nums[i], chosen, out);
            //@ undo
            chosen.remove(chosen.size() - 1);
        //@ -
        }
    }

    static List<List<Integer>> combinations(int[] nums, int target) {
        //@ start
        Arrays.sort(nums);
        List<List<Integer>> out = new ArrayList<>();
        extend(nums, 0, target, new ArrayList<>(), out);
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
        int target = Integer.parseInt(in.readLine().trim());
        List<List<Integer>> lines = combinations(nums, target);
        if (lines.isEmpty()) System.out.println("EMPTY");
        StringBuilder out = new StringBuilder();
        for (List<Integer> line : lines) {
            StringJoiner row = new StringJoiner(" ");
            for (int x : line) row.add(String.valueOf(x));
            out.append(row).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
