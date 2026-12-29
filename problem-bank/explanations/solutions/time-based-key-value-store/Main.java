import java.io.*;
import java.util.*;

public class Main {
    record Version(int time, String value) {}

    static List<String> run(String[][] ops) {
        //@ start
        Map<String, List<Version>> store = new HashMap<>();
        List<String> out = new ArrayList<>();
        for (String[] op : ops) {
            store.putIfAbsent(op[1], new ArrayList<>());
            List<Version> versions = store.get(op[1]);
            if (op[0].equals("set")) {
                //@ set
                versions.add(new Version(Integer.parseInt(op[3]), op[2]));
            //@ -
            } else {
                //@ get
                int time = Integer.parseInt(op[2]);
                int low = 0, high = versions.size();
                while (low < high) {
                    //@ half
                    int mid = (low + high) / 2;
                    if (versions.get(mid).time() <= time) low = mid + 1;
                    else high = mid;
                //@ -
                }
                //@ answer
                out.add(low == 0 ? "NONE" : versions.get(low - 1).value());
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
        String[][] ops = new String[Integer.parseInt(in.readLine().trim())][];
        for (int i = 0; i < ops.length; i++) ops[i] = in.readLine().trim().split(" ");
        StringBuilder out = new StringBuilder();
        for (String answer : run(ops)) out.append(answer).append("\n");
        System.out.print(out);
    //@ -
    }
}
